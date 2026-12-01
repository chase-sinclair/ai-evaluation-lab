"""One-shot independent gold check of E01-E36 by gemini-4-neon. Review is separate.

Sends each frozen request once, in order, with no retries. Before each request, the
accounted spend plus that request's worst-case cost must stay within the approved cap. The
key is read from GEMINI_API_KEY at run time and is never written to disk or printed.
"""

import argparse
import gzip
import hashlib
import json
import os
import subprocess
from decimal import Decimal
from time import perf_counter

import httpx

from eval_lab.core.hashes import canonical, digest
from experiments.workflow_decomposition.gold_check import (
    API_REVISION,
    CAP,
    FROZEN,
    MODEL,
    MODEL_URL,
    NAME,
    OUTPUT,
    REPO,
    URL,
    build,
    charge,
    output_text,
)

# Filled when the check is frozen: proposal digest, manifest file SHA-256, bodies digest.
APPROVAL: tuple[str, str, str] = (
    "1ef9c4798c864c2f75bfe0d1f7f6e37e2e03c0606d3fdf9cbd3a6ee7385930b8",
    "2e4cca44792366cf38b95875c53e92476b143a488fb75a6b345732ac9ffa98a2",
    "9747d2c60c1472d15a25b3745a8e8c6c5bac6b141b13f33235bd429f3bb8b051",
)
# Last accepted checkpoint. Only the files below may differ at the reviewed revision.
BASE = "92f2973"
EXTENSIONS = {
    "docs/PROGRESS.md",
    "docs/verification.md",
    "docs/experiment08_workflow_decomposition_design.md",
    "experiments/workflow_decomposition/README.md",
    "experiments/workflow_decomposition/protocol.md",
    "experiments/workflow_decomposition/gold_check.py",
    "experiments/workflow_decomposition/proposals/gold-check-r1/manifest.json",
    "experiments/workflow_decomposition/proposals/gold-check-r1/bodies.json.gz",
    "scripts/acquire_gold_check.py",
    "tests/test_gold_check.py",
}


def require(test, message):
    if not test:
        raise ValueError(message)


def preflight(auth: str):
    approval, file_sha, bodies_sha = APPROVAL
    require(approval and auth == approval, "external approval")
    data = (FROZEN / "manifest.json").read_bytes()
    require(hashlib.sha256(data).hexdigest() == file_sha, "manifest file")
    manifest = json.loads(data)
    stored = manifest.pop("proposal_digest")
    plan, bodies = build()
    require(stored == digest(plan) == approval and plan == manifest, "source or manifest drift")
    require(
        digest(bodies) == bodies_sha
        and json.loads(gzip.decompress((FROZEN / "bodies.json.gz").read_bytes())) == bodies,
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


def save(path, value):
    with path.open("xb") as f:
        f.write(canonical(value).encode())


def headers(key: str) -> dict:
    return {"x-goog-api-key": key, "Api-Revision": API_REVISION}


class Guard:
    """Each outgoing request must be the pending approved body, to the approved URL."""

    def __init__(self):
        self.pending = None

    def check(self, request: httpx.Request):
        body, self.pending = self.pending, None
        require(body is not None, "unapproved HTTP")
        require(request.method == "POST" and str(request.url) == URL, "unapproved HTTP")
        require(json.loads(request.content) == body, "wire body mismatch")


def destination(attempt: int):
    return REPO / "results" / (NAME if attempt == 1 else f"{NAME}-attempt{attempt}")


def prior_spend(attempt: int) -> Decimal:
    """Accounted spend of every earlier attempt. Each must exist and be sealed."""
    total = Decimal(0)
    for n in range(1, attempt):
        seal = destination(n) / "seal.json"
        require(seal.exists(), "earlier attempt")
        value = json.loads(seal.read_text(encoding="utf-8"))
        require(value["attempts_without_accounting"] == 0, "earlier attempt")
        total += Decimal(value["accounted_usd"])
    return total


def acquire(auth, reviewed, allowance, *, attempt=1, mock=None, dest=None, key=None):
    plan, bodies = preflight(auth)
    require(isinstance(attempt, int) and attempt >= 1, "attempt")
    run = destination(attempt)
    dest = dest or run
    largest = max(Decimal(r["worst_case_usd"]) for r in plan["requests"])
    # The cap covers every attempt: earlier attempts' spend counts against it.
    require(
        allowance.is_finite()
        and largest <= allowance
        and prior_spend(attempt) + allowance <= CAP
        and not dest.exists(),
        "budget or used destination",
    )
    key = key or os.environ.get("GEMINI_API_KEY")
    require(bool(key), "GEMINI_API_KEY")
    timeout = httpx.Timeout(connect=10, write=30, pool=10, read=900)
    if mock is None:
        require(dest == run, "fixed live destination")
        checkout(reviewed)
        with httpx.Client(timeout=30, trust_env=False, follow_redirects=False) as lookup:
            info = lookup.get(MODEL_URL, headers=headers(key))
            require(info.status_code == 200, "model access")
            require(info.json().get("name") == f"models/{MODEL}", "model access")
    else:
        require(isinstance(mock, httpx.MockTransport), "mock transport required")
    dest.mkdir(parents=True, exist_ok=False)
    guard = Guard()
    spent = Decimal(0)
    ids, seen = set(), set()
    sent = finished = exhaustions = accounted = 0
    failure = stop = None
    try:
        save(dest / "plan.json", dict(digest=auth, revision=reviewed, allowance=str(allowance)))
        with httpx.Client(
            transport=mock,
            timeout=timeout,
            trust_env=False,
            follow_redirects=False,
            event_hooks={"request": [guard.check]},
        ) as http:
            for row, payload in zip(plan["requests"], bodies, strict=True):
                require(digest(payload) == row["body_hash"], "body binding")
                require(sent < plan["request_ceiling"], "request ceiling")
                if spent + Decimal(row["worst_case_usd"]) > allowance:
                    stop = "spending_guard"
                    break
                sent += 1
                prefix = f"{sent:03}"
                save(dest / (prefix + ".request"), dict(body=payload, id=row["id"]))
                guard.pending = payload
                start = perf_counter()
                reply = http.post(URL, json=payload, headers=headers(key))
                latency = perf_counter() - start
                with (dest / (prefix + ".response-body")).open("xb") as original:
                    original.write(reply.content)
                if reply.status_code != 200:
                    save(
                        dest / "provider-error.json",
                        dict(status=reply.status_code, id=row["id"], body=reply.text[:4000]),
                    )
                    raise ValueError(f"provider status {reply.status_code}")
                raw = reply.json()
                save(dest / (prefix + ".response"), dict(raw=raw, latency=latency))
                # Priced before any other check: a response the run rejects is still billed.
                cost, billed_in, billed_out = charge(raw)
                spent += cost
                accounted += 1
                # With store false the API issues no interaction ID; if one is sent it
                # must be well formed and unique. A byte-identical body is a replay.
                rid = raw.get("id")
                if rid is not None:
                    require(
                        isinstance(rid, str)
                        and rid
                        and rid.isascii()
                        and not any(c.isspace() for c in rid)
                        and rid not in ids,
                        "response ID",
                    )
                    ids.add(rid)
                fingerprint = hashlib.sha256(reply.content).hexdigest()
                require(fingerprint not in seen, "response replay")
                seen.add(fingerprint)
                event = dict(
                    cost=str(cost),
                    input_tokens=billed_in,
                    output_tokens=billed_out,
                    latency=latency,
                    served_model=raw.get("model"),
                )
                require(spent <= allowance, "accounting breach")
                require(billed_out <= OUTPUT, "output bound")
                served = str(raw.get("model", "")).removeprefix("models/")
                require(served == MODEL or served.startswith(MODEL + "-"), "served model")
                require(raw.get("service_tier") == "standard", "service tier")
                status = raw.get("status")
                if status == "incomplete":
                    exhaustions += 1
                    save(dest / (prefix + ".event"), event | {"outcome": "incomplete"})
                    continue
                require(status == "completed" and not raw.get("errors"), "failed interaction")
                save(
                    dest / (prefix + ".event"),
                    event | {"outcome": "completed", "text": output_text(raw)},
                )
                finished += 1
        if stop is None:
            require(finished + exhaustions == len(bodies), "final reconciliation")
    except BaseException as exc:
        failure = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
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
                incomplete=exhaustions,
                planned=len(bodies),
                accounted_usd=str(spent),
                allowance_usd=str(allowance),
                attempts_without_accounting=sent - accounted,
            ),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--approval", required=True)
    parser.add_argument("--reviewed-revision", required=True)
    parser.add_argument("--cap-usd", type=Decimal, required=True)
    parser.add_argument(
        "--confirm-current-standard-rates", required=True, choices=["neon 3.00/15.00"]
    )
    parser.add_argument("--confirm-paid-tier-billing", action="store_true", required=True)
    parser.add_argument("--attempt", type=int, default=1)
    args = parser.parse_args()
    acquire(args.approval, args.reviewed_revision, args.cap_usd, attempt=args.attempt)
