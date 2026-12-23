"""One-shot decision-disputes acquisition. Grading is separate and offline.

Sends the frozen requests of one scope once, in order. Arm A bodies are built from the
sealed first answer by frozen code. Before each request, the accounted spend plus that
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

from eval_lab.core.hashes import digest
from experiments.decision_disputes.disputes import challenges
from experiments.decision_disputes.proposal import (
    MODELS,
    REPO,
    SCOPES,
    bound,
    build,
    frozen_dir,
    materialize,
    name,
)
from experiments.model_context.accounting import charge
from experiments.workflow_decomposition.cases import load
from scripts.acquire_recovery import WireGuard, require
from scripts.acquire_workflow_decomposition import exhausted, output_text, save, timeout

# Filled when a scope is frozen: proposal digest, manifest file SHA-256, bodies digest.
# A scope that is not listed cannot be sent.
APPROVALS: dict[str, tuple[str, str, str]] = {}
# Proposals already sent once: the same digests, then the revision they were sent from. Their
# sealed ledgers replay only at that revision, since later edits change the sources.
RETIRED: dict[str, tuple[str, str, str, str]] = {
    "development-r1": (
        "0eac0369e9292f15df80646c4c63564a2c4c5cc8ce2a6e592e5687ab68fbe74e",
        "23b1f571d771a2a636ca8cd2695337f5365cefddfe5f62a8637999eb4bfcae7e",
        "5dbdd4313223b76323d23b323a4d523464770b7553daad5ab0db19c17edc8686",
        "52afd1296f097433085d6adf3ff9048670bac0e6",
    ),
    "development-r2": (
        "724f4ff489da895e4b8b08378f5bb62ebd99b8ca97fbb2a0db46b2231ae5e52e",
        "a0d8a88c8d7ceabd5b7d1516b9be3d781f20142c8a0dc37b6fb029f5bc0c9c7b",
        "d8515414e7b118fdba8cb5f726348221031b6ed44eeb3ac30c01e250d47b2197",
        "696a6a339f1fc2ef28199d682b3d53cded884d83",
    ),
}
# Last accepted Lab checkpoint: the recorded first pilot. Only the files below may differ at the
# reviewed revision.
BASE = "291f301"
EXTENSIONS = {
    "docs/PROGRESS.md",
    "docs/verification.md",
    "docs/experiment09_decision_disputes_design.md",
    "experiments/decision_disputes/__init__.py",
    "experiments/decision_disputes/__main__.py",
    "experiments/decision_disputes/README.md",
    "experiments/decision_disputes/protocol.md",
    "experiments/decision_disputes/disputes.md",
    "experiments/decision_disputes/challenges.yaml",
    "experiments/decision_disputes/disputes.py",
    "experiments/decision_disputes/prompts.py",
    "experiments/decision_disputes/proposal.py",
    "experiments/decision_disputes/analysis.py",
    "experiments/decision_disputes/proposals/development-r2/manifest.json",
    "experiments/decision_disputes/proposals/development-r2/bodies.json.gz",
    "scripts/acquire_decision_disputes.py",
    "tests/test_decision_disputes.py",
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


class Lookup:
    """Cases and challenges by ID, for building arm A bodies."""

    def __init__(self, split: str):
        self.cases = {c.id: c for c in load(split)}
        self.challenges = {(k, c.id): c for k, rows in challenges(split).items() for c in rows}


def payload_for(row: dict, frozen: dict, lookup: Lookup, texts: dict):
    """The exact body to send, or None and the reason it is skipped."""
    require(digest(frozen) == row["body_hash"], "body binding")
    if row["upstream"] is None:
        require(bound(frozen) <= row["input_bound"], "input bound")
        return frozen, ""
    answer = texts.get(row["upstream"])
    if not answer:
        return None, "upstream_no_output"
    case = lookup.cases[row["case"]]
    challenge = lookup.challenges[row["case"], row["challenge"]]
    model = MODELS[row["model"]]
    require(materialize(case, model, challenge, "") == frozen, "template")
    payload = materialize(case, model, challenge, answer)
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
        with openai.OpenAI(max_retries=0, base_url="https://api.openai.com/v1") as access:
            for model in MODELS.values():
                require(access.models.retrieve(model).id == model, "model access")
    else:
        require(isinstance(mock, httpx.MockTransport), "mock transport required")
    lookup = Lookup(plan["split"])
    dest.mkdir(parents=True, exist_ok=False)
    guard = WireGuard()
    spent = Decimal(0)
    ids, texts = set(), {}
    sent = finished = exhaustions = skipped = accounted = 0
    failure = stop = None

    def verify_wire(request):
        guard.check(request)
        with (dest / f"{sent:04}.request-body").open("xb") as wire:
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
                payload, reason = payload_for(row, frozen, lookup, texts)
                if payload is None:
                    save(dest / f"skip-{row['id']}.json", dict(id=row["id"], reason=reason))
                    skipped += 1
                    continue
                require(sent < plan["request_ceiling"], "request ceiling")
                if spent + Decimal(row["worst_case_usd"]) > allowance:
                    stop = "spending_guard"
                    break
                sent += 1
                prefix = f"{sent:04}"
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
            with (dest / f"{sent:04}.response-body").open("xb") as original:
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
