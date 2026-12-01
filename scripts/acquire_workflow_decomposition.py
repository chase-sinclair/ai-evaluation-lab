"""One-shot workflow-decomposition acquisition. Grading is separate and offline.

Sends the frozen requests of one scope once, in order. Stage-2 bodies are materialized from
the sealed stage-1 text by frozen code. Before each request, the accounted spend plus that
request's worst-case cost must stay within the approved cap.
"""

import argparse
import gzip
import hashlib
import json
import subprocess
from decimal import Decimal
from time import perf_counter

import httpx
import openai

from eval_lab.core.hashes import canonical, digest
from experiments.model_context.accounting import charge
from experiments.workflow_decomposition.cases import load
from experiments.workflow_decomposition.proposal import (
    MODELS,
    REPO,
    SCOPES,
    bound,
    build,
    frozen_dir,
    materialize,
    name,
    template,
)
from scripts.acquire_recovery import WireGuard, require

# Filled when a scope is frozen: proposal digest, manifest file SHA-256, bodies digest.
# A scope that is not listed cannot be sent.
APPROVALS: dict[str, tuple[str, str, str]] = {
    "evaluation": (
        "c063d15506e3ade1d9af781274f6d74d29261e3b9a9764df39da8782b2977616",
        "6b4400c31de6a5dd2f888fc32e6f856830dc980270da139607ace7acd4b0873e",
        "7af5304e816907f33f9f63af2f4a03fa47f03046e9e717fcfe521c51fb20d2d1",
    ),
}
# Scopes already sent once, with their digests and the revision they were sent from. Their
# sealed ledgers replay only at that revision, since later pilot edits change the sources.
RETIRED: dict[str, tuple[str, str, str, str]] = {
    "development": (
        "a423c2275e5200c2b9d868096aa62a1f4df63060d82a005b02a446ee2c97d20b",
        "78f825d67614a4586c51f6cb8bbcc6d592db5fe0f9e2ed6e4517b28ac45241c2",
        "f243de50c904cc71da61da75fa9096d2e4c1cb566f559e84d8796e4d6eb945b5",
        "3e6bc0f6fedd1bd4415178636a400f8d22ecc195",
    ),
}
# Last accepted Lab checkpoint: the recorded gold check. Only the files below may differ at
# the reviewed revision.
BASE = "cfb0a11"
EXTENSIONS = {
    "docs/PROGRESS.md",
    "docs/verification.md",
    "docs/experiment08_workflow_decomposition_design.md",
    "experiments/workflow_decomposition/__init__.py",
    "experiments/workflow_decomposition/__main__.py",
    "experiments/workflow_decomposition/README.md",
    "experiments/workflow_decomposition/protocol.md",
    "experiments/workflow_decomposition/facts.md",
    "experiments/workflow_decomposition/policy.md",
    "experiments/workflow_decomposition/schema.py",
    "experiments/workflow_decomposition/policy_engine.py",
    "experiments/workflow_decomposition/cases.py",
    "experiments/workflow_decomposition/dev_cases.yaml",
    "experiments/workflow_decomposition/eval_cases.yaml",
    "experiments/workflow_decomposition/prompts.py",
    "experiments/workflow_decomposition/grader.py",
    "experiments/workflow_decomposition/proposal.py",
    "experiments/workflow_decomposition/analysis.py",
    "experiments/workflow_decomposition/proposals/development-r1/manifest.json",
    "experiments/workflow_decomposition/proposals/development-r1/bodies.json.gz",
    "experiments/workflow_decomposition/proposals/evaluation-r1/manifest.json",
    "experiments/workflow_decomposition/proposals/evaluation-r1/bodies.json.gz",
    "scripts/acquire_workflow_decomposition.py",
    "tests/test_workflow_decomposition.py",
}


def preflight(scope: str, auth: str):
    require(scope in APPROVALS and auth == APPROVALS[scope][0], "external approval")
    approval, file_sha, bodies_sha = APPROVALS[scope]
    folder = frozen_dir(scope)
    data = (folder / "manifest.json").read_bytes()
    require(hashlib.sha256(data).hexdigest() == file_sha, "manifest file")
    manifest = json.loads(data)
    stored = manifest.pop("proposal_digest")
    plan, bodies = build(scope)
    require(stored == digest(plan) == approval and plan == manifest, "source or manifest drift")
    require(
        digest(bodies) == bodies_sha
        and json.loads(gzip.decompress((folder / "bodies.json.gz").read_bytes())) == bodies,
        "frozen bodies",
    )
    return plan, bodies


def timeout() -> httpx.Timeout:
    return httpx.Timeout(connect=10, write=30, pool=10, read=900)


def checkout(reviewed):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=REPO, text=True).strip()

    require(reviewed == git("rev-parse", "HEAD") and not git("status", "--porcelain"), "checkout")
    git("merge-base", "--is-ancestor", BASE, reviewed)
    require(
        set(git("diff", "--name-only", BASE, reviewed).splitlines()) <= EXTENSIONS,
        "extension scope",
    )
    require(
        git("remote", "get-url", "origin").removesuffix(".git")
        == "https://github.com/chase-sinclair/ai-evaluation-lab",
        "repository",
    )


def save(path, value):
    with path.open("xb") as f:
        f.write(canonical(value).encode())


def exhausted(raw, payload) -> bool:
    return (
        raw.get("status") == "incomplete"
        and raw.get("error") is None
        and (raw.get("incomplete_details") or {}).get("reason") == "max_output_tokens"
        and raw["usage"]["output_tokens"] == payload["max_output_tokens"]
    )


def output_text(raw: dict) -> str:
    """Concatenated output text. A refusal yields no text."""
    parts = [
        c
        for x in raw.get("output", [])
        if isinstance(x, dict) and x.get("type") == "message"
        for c in x.get("content", [])
        if isinstance(c, dict)
    ]
    if any(c.get("type") == "refusal" for c in parts):
        return ""
    return "".join(c["text"] for c in parts if c.get("type") == "output_text")


def stage_two(row, case, texts):
    """The body to send for a stage-2 row, or None and a skip reason."""
    model, call = MODELS[row["model"]], row["call"]
    payload, reason = materialize(case, model, call, texts.get(row["upstream"]))
    if payload is None:
        return None, reason
    require(digest(template(case, model, call)) == row["body_hash"], "template")
    if bound(payload) > row["input_bound"]:
        return None, "oversize"
    return payload, ""


def acquire(scope, auth, reviewed, allowance, *, mock=None, dest=None):
    plan, bodies = preflight(scope, auth)
    run = REPO / "results" / name(scope)
    dest = dest or run
    largest = max(Decimal(r["worst_case_usd"]) for r in plan["requests"])
    require(
        allowance.is_finite()
        and largest <= allowance <= SCOPES[scope]["cap"]
        and not dest.exists(),
        "budget or used destination",
    )
    if mock is None:
        require(dest == run, "fixed live destination")
        checkout(reviewed)
        with openai.OpenAI(max_retries=0, base_url="https://api.openai.com/v1") as lookup:
            for model in MODELS.values():
                require(lookup.models.retrieve(model).id == model, "model access")
    else:
        require(isinstance(mock, httpx.MockTransport), "mock transport required")
    cases = {c.id: c for c in load(plan["split"])}
    dest.mkdir(parents=True, exist_ok=False)
    guard = WireGuard()
    spent = Decimal(0)
    ids, texts = set(), {}
    sent = finished = exhaustions = skipped = accounted = 0
    failure = stop = None

    def verify_wire(request):
        guard.check(request)
        with (dest / f"{sent:03}.request-body").open("xb") as wire:
            wire.write(request.content)

    try:
        save(dest / "plan.json", dict(digest=auth, revision=reviewed, allowance=str(allowance)))
        with (
            httpx.Client(
                transport=mock,
                follow_redirects=False,
                trust_env=False,
                event_hooks={"request": [verify_wire]},
            ) as http,
            openai.OpenAI(
                api_key="mock" if mock else None,
                base_url="https://api.openai.com/v1",
                http_client=http,
                max_retries=0,
                timeout=timeout(),
            ) as client,
        ):
            for row, frozen in zip(plan["requests"], bodies, strict=True):
                if row["stage"] == 1:
                    require(digest(frozen) == row["body_hash"], "body binding")
                    require(bound(frozen) <= row["input_bound"], "input bound")
                    payload = frozen
                else:
                    payload, reason = stage_two(row, cases[row["case"]], texts)
                    if payload is None:
                        save(dest / f"skip-{row['id']}.json", dict(id=row["id"], reason=reason))
                        skipped += 1
                        continue
                require(sent < plan["request_ceiling"], "request ceiling")
                if spent + Decimal(row["worst_case_usd"]) > allowance:
                    stop = "spending_guard"
                    break
                sent += 1
                prefix = f"{sent:03}"
                body_sha = digest(payload)
                save(dest / (prefix + ".request"), dict(body=payload, hash=body_sha, id=row["id"]))
                guard.pending = {"body": payload, "body_sha256": body_sha}
                start = perf_counter()
                reply = client.responses.with_raw_response.create(**payload)
                latency = perf_counter() - start
                with (dest / (prefix + ".response-body")).open("xb") as original:
                    original.write(reply.http_response.content)
                raw = reply.http_response.json()
                save(
                    dest / (prefix + ".response"),
                    dict(
                        raw=raw,
                        latency=latency,
                        body_hash=body_sha,
                        request_id=reply.headers.get("x-request-id"),
                    ),
                )
                rid = raw.get("id")
                require(
                    isinstance(rid, str)
                    and rid.startswith("resp_")
                    and len(rid) > 5
                    and rid.isascii()
                    and not any(c.isspace() for c in rid)
                    and rid not in ids,
                    "response ID",
                )
                ids.add(rid)
                cost = charge(raw, payload["model"], row["input_bound"])
                spent += cost
                accounted += 1
                require(spent <= allowance, "accounting breach")
                event = {"cost": str(cost), "model_latency": latency, "served_model": raw["model"]}
                if exhausted(raw, payload):
                    exhaustions += 1
                    save(dest / (prefix + ".event"), event | {"outcome": "output_exhaustion"})
                    continue
                require(
                    raw.get("status") == "completed"
                    and not raw.get("error")
                    and not raw.get("incomplete_details"),
                    "incomplete or failed",
                )
                texts[row["id"]] = output_text(raw)
                save(
                    dest / (prefix + ".event"),
                    event | {"outcome": "completed", "text": texts[row["id"]]},
                )
                finished += 1
        if stop is None:
            require(finished + exhaustions + skipped == len(bodies), "final reconciliation")
    except BaseException as exc:
        failure = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
        if isinstance(exc, openai.APIStatusError):
            with (dest / f"{sent:03}.response-body").open("xb") as original:
                original.write(exc.response.content)
            save(
                dest / "provider-error.json",
                dict(status=exc.status_code, body=exc.body, request_id=exc.request_id),
            )
        raise
    finally:
        hashes = {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.iterdir())
        }
        save(
            dest / "seal.json",
            dict(
                files=hashes,
                ledger_hash=digest(hashes),
                failure=failure,
                stop=stop,
                requests_attempted=sent,
                finished=finished,
                exhausted=exhaustions,
                skipped=skipped,
                planned=len(bodies),
                accounted_usd=str(spent),
                allowance_usd=str(allowance),
                attempts_without_accounting=sent - accounted,
            ),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--scope", required=True, choices=list(SCOPES))
    parser.add_argument("--approval", required=True)
    parser.add_argument("--reviewed-revision", required=True)
    parser.add_argument("--cap-usd", type=Decimal, required=True)
    parser.add_argument(
        "--confirm-current-standard-rates",
        required=True,
        choices=["luna 0.10/0.01/0.125/0.50 sol 2.00/0.10/2.50/10.00"],
    )
    parser.add_argument("--confirm-credit-and-project-limits", action="store_true", required=True)
    args = parser.parse_args()
    acquire(args.scope, args.approval, args.reviewed_revision, args.cap_usd)
