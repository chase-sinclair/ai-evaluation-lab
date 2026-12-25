"""One-shot unclear-questions acquisition over three providers. Grading is separate and offline.

Sends the frozen requests of one scope once, in order. A review body is built from the sealed
answer it reviews by frozen code. Before each request, the accounted spend plus that request's
worst-case cost must stay within the approved cap.

Credentials come only from the caller's environment: OPENAI_API_KEY and ANTHROPIC_API_KEY, or
GEMINI_API_KEY for the outside check. Nothing here stores or logs them.
"""

import argparse
import gzip
import hashlib
import json
import os
import subprocess
from collections import Counter
from contextlib import ExitStack
from decimal import Decimal
from time import perf_counter

import anthropic
import httpx
import httpx2
import openai

from eval_lab.core.hashes import digest
from experiments.claude_context import accounting as claude_accounting
from experiments.finops_sql.v3.proposal import OUTPUT
from experiments.model_context import accounting as gpt_accounting
from experiments.unclear_questions import prompts
from experiments.unclear_questions.pairs import load
from experiments.unclear_questions.prompts import family
from experiments.unclear_questions.proposal import REPO, SCOPES, bound, build, frozen_dir, name
from experiments.workflow_decomposition import gold_check as google
from scripts import acquire_claude_context as claude_run
from scripts import acquire_workflow_decomposition as gpt_run
from scripts.acquire_gold_check import headers as google_headers
from scripts.acquire_recovery import require
from scripts.acquire_workflow_decomposition import exhausted, output_text, save

# Filled when a scope is frozen: proposal digest, manifest file SHA-256, bodies digest.
# A scope that is not listed cannot be sent.
APPROVALS: dict[str, tuple[str, str, str]] = {}
# Proposals already sent once: the same digests, then the revision they were sent from. Their
# sealed ledgers replay only at that revision, since later edits change the sources.
RETIRED: dict[str, tuple[str, str, str, str]] = {
    "pilot": (
        "7f7fed9da9c3493601ec41ef589ddc2b21e0ffd565608028fdf1cd46df318164",
        "b88a7aeb0d9a91c5d76a8c25bc038d56263fb322602879891aea828b59f917e1",
        "94eaac2f284db4bacb006a6d6dd71824cd34fb3af15ec2a01b1a29ec95580c23",
        "5bd6f8eb9d755a7417583e59bb26c957e0d9a7aa",
    ),
    "outside": (
        "0128b2e7bb366645c2a5025c45016bbee959a47d0116787fcbc75502e5ca5c90",
        "33ab333f53e0b2ed0c324a0390f9f60572e8c37c3db21607e2e6100de34c69f4",
        "37070eb9ad03e67c3a863b70320bdc8a9a099afce4597e52513f5810203f9735",
        "1739c1c33af61fab210789a33f75f5e6de064d90",
    ),
}
# Last accepted Lab checkpoint: the recorded pilot. Only the files below may differ at the
# reviewed revision.
BASE = "6b275d6"
EXTENSIONS = {
    "docs/PROGRESS.md",
    "docs/verification.md",
    "docs/experiment10_pilot_results.md",
    "docs/experiment10_unclear_questions_design.md",
    "experiments/unclear_questions/__init__.py",
    "experiments/unclear_questions/__main__.py",
    "experiments/unclear_questions/README.md",
    "experiments/unclear_questions/protocol.md",
    "experiments/unclear_questions/pairs.yaml",
    "experiments/unclear_questions/pairs.py",
    "experiments/unclear_questions/keys.json",
    "experiments/unclear_questions/keys.py",
    "experiments/unclear_questions/prompts.py",
    "experiments/unclear_questions/outside.py",
    "experiments/unclear_questions/proposal.py",
    "experiments/unclear_questions/analysis.py",
    "experiments/unclear_questions/proposals/outside-r1/manifest.json",
    "experiments/unclear_questions/proposals/outside-r1/bodies.json.gz",
    "scripts/acquire_unclear_questions.py",
    "tests/test_unclear_questions.py",
}
OPENAI_URL = "https://api.openai.com/v1"
URLS = {
    "openai": OPENAI_URL + "/responses",
    "anthropic": claude_run.URL,
    "google": google.URL,
}
TESTED = "luna 0.10/0.01/0.125/0.50 haiku 0.10/0.01/0.125/0.50 sol 2.00/0.10/2.50/10.00"
RATES = {"pilot": TESTED, "outside": "neon 3.00/15.00", "evaluation": TESTED}


class WireGuard:
    """Only the pending body may leave, once, and only to its own provider's endpoint."""

    def __init__(self):
        self.pending = None

    def check(self, request):
        payload, self.pending = self.pending, None
        require(
            payload is not None
            and request.method == "POST"
            and str(request.url) == URLS[family(payload["model"])],
            "unapproved HTTP",
        )
        require(json.loads(request.content) == payload, "wire body mismatch")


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


def reply_fields(text: str, first: str, allowed: tuple, second: str) -> tuple[str, str] | None:
    """The two strings of a reply, or None. Claude may change the case of an enum value."""
    try:
        reply = json.loads(text)
    except ValueError:
        return None
    if not isinstance(reply, dict) or set(reply) != {first, second}:
        return None
    if not all(isinstance(v, str) for v in reply.values()) or not reply[second].strip():
        return None
    choice = reply[first].lower()
    return (choice, reply[second]) if choice in allowed else None


def payload_for(row: dict, frozen: dict, pairs: dict, texts: dict):
    """The exact body to send, or None and the reason it is skipped."""
    require(digest(frozen) == row["body_hash"], "body binding")
    if row["upstream"] is None:
        require(bound(frozen) <= row["input_bound"], "input bound")
        return frozen, ""
    question = pairs[row["pair"]].question(row["side"])
    require(prompts.review(question, "") == frozen, "template")
    reply = reply_fields(texts.get(row["upstream"], ""), "kind", prompts.KINDS, "text")
    if reply is None or reply[0] != "sql":
        return None, "no_query"
    payload = prompts.review(question, reply[1])
    return (payload, "") if bound(payload) <= row["input_bound"] else (None, "oversize")


def cost_of(raw: dict, model: str, limit: int) -> Decimal:
    if family(model) == "openai":
        return gpt_accounting.charge(raw, model, limit)
    if family(model) == "anthropic":
        return claude_accounting.charge(raw, model, limit)
    served = str(raw.get("model", "")).removeprefix("models/")
    require(served == model or served.startswith(model + "-"), "served model")
    require(raw.get("service_tier") == "standard", "service tier")
    cost, billed_in, billed_out = google.charge(raw)
    require(billed_in <= limit and billed_out <= google.OUTPUT, "token accounting")
    return cost


def ending(raw: dict, payload: dict) -> tuple[str, str]:
    """How an accounted receipt ended, and its text. Raises when the run must stop."""
    provider = family(payload["model"])
    if provider == "google":
        if raw.get("status") == "incomplete":
            return "output_exhaustion", ""
        require(raw.get("status") == "completed" and not raw.get("errors"), "failed interaction")
        return "completed", google.output_text(raw)
    if provider == "openai":
        if exhausted(raw, payload):
            return "output_exhaustion", ""
        require(
            raw.get("status") == "completed"
            and not raw.get("error")
            and not raw.get("incomplete_details"),
            "incomplete or failed",
        )
        return "completed", output_text(raw)
    blocks, reason = raw.get("content"), raw.get("stop_reason")
    require(isinstance(blocks, list) and all(isinstance(b, dict) for b in blocks), "content")
    if reason == "max_tokens":
        require(raw["usage"]["output_tokens"] == OUTPUT, "max_tokens below the frozen ceiling")
        return "output_exhaustion", ""
    if reason == "refusal":
        return "refusal", ""
    require(reason == "end_turn", f"unexpected stop reason {reason!r}")
    return "completed", "".join(b.get("text", "") for b in blocks if b.get("type") == "text")


def receipt_id(raw: dict, model: str, seen: set) -> str:
    """A well-formed ID not seen before in this run. Google issues none when store is false."""
    prefix = {"openai": "resp_", "anthropic": "msg_", "google": ""}[family(model)]
    rid = raw.get("id")
    if rid is None and not prefix:
        rid = digest(raw)
    require(
        isinstance(rid, str)
        and rid.startswith(prefix)
        and len(rid) > len(prefix)
        and rid.isascii()
        and not any(c.isspace() for c in rid)
        and rid not in seen,
        "response ID",
    )
    return rid


def google_key() -> str:
    key = os.environ.get("GEMINI_API_KEY")
    require(bool(key), "GEMINI_API_KEY")
    return key


def request_id(reply) -> str | None:
    return reply.headers.get("x-request-id") or reply.headers.get("request-id")


def check_access(models: list[str]):
    """Every key must work and every model must be served before anything is written or sent."""
    for model in models:
        if family(model) == "google":
            with httpx.Client(timeout=30, trust_env=False, follow_redirects=False) as lookup:
                reply = lookup.get(google.MODEL_URL, headers=google_headers(google_key()))
            served = reply.status_code == 200 and reply.json().get("name") == f"models/{model}"
        else:
            library, url = {
                "openai": (openai.OpenAI, OPENAI_URL),
                "anthropic": (anthropic.Anthropic, claude_run.BASE_URL),
            }[family(model)]
            with library(max_retries=0, base_url=url, timeout=30) as client:
                served = client.models.retrieve(model).id == model
        require(served, "model access")


def open_endpoints(stack: ExitStack, families: set, mock: dict | None, hook) -> dict:
    """One send function per provider the plan uses. Each returns the plain HTTP reply."""
    options = dict(follow_redirects=False, trust_env=False, event_hooks={"request": [hook]})
    key, transports, send = "mock" if mock else None, mock or {}, {}
    if "openai" in families:
        http = stack.enter_context(httpx.Client(transport=transports.get("openai"), **options))
        gpt = stack.enter_context(
            openai.OpenAI(
                api_key=key,
                base_url=OPENAI_URL,
                http_client=http,
                max_retries=0,
                timeout=gpt_run.timeout(),
            )
        )
        send["openai"] = lambda body: gpt.responses.with_raw_response.create(**body).http_response
    if "anthropic" in families:
        http2 = stack.enter_context(httpx2.Client(transport=transports.get("anthropic"), **options))
        claude = stack.enter_context(
            anthropic.Anthropic(
                api_key=key,
                base_url=claude_run.BASE_URL,
                http_client=http2,
                max_retries=0,
                timeout=claude_run.timeout(),
            )
        )
        send["anthropic"] = lambda body: (
            claude.messages.with_raw_response.create(**body).http_response
        )
    if "google" in families:
        plain = stack.enter_context(
            httpx.Client(transport=transports.get("google"), timeout=gpt_run.timeout(), **options)
        )
        secret = google_headers(key or google_key())
        send["google"] = lambda body: plain.post(
            google.URL, json=body, headers=secret
        ).raise_for_status()
    return send


def acquire(scope, auth, reviewed, allowance, *, mock=None, dest=None):
    """`mock` maps each provider the plan uses to a test transport."""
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
    models = sorted({b["model"] for b in bodies})
    families = {family(m) for m in models}
    if mock is None:
        require(dest == run, "fixed live destination")
        checkout(reviewed)
        check_access(models)
    else:
        kinds = (httpx.MockTransport, httpx2.MockTransport)
        require(
            families <= set(mock) and all(isinstance(t, kinds) for t in mock.values()),
            "mock transports required",
        )
    pairs = load(plan["split"])
    dest.mkdir(parents=True, exist_ok=False)
    guard = WireGuard()
    spent = Decimal(0)
    seen, texts, ends = set(), {}, Counter()
    sent = accounted = 0
    failure = stop = None

    def verify_wire(request):
        guard.check(request)
        with (dest / f"{sent:04}.request-body").open("xb") as wire:
            wire.write(request.content)

    try:
        save(dest / "plan.json", dict(digest=auth, revision=reviewed, allowance=str(allowance)))
        with ExitStack() as stack:
            send = open_endpoints(stack, families, mock, verify_wire)
            for row, frozen in zip(plan["requests"], bodies, strict=True):
                payload, reason = payload_for(row, frozen, pairs, texts)
                if payload is None:
                    save(dest / f"skip-{row['id']}.json", dict(id=row["id"], reason=reason))
                    ends["skipped"] += 1
                    continue
                require(sent < plan["request_ceiling"], "request ceiling")
                if spent + Decimal(row["worst_case_usd"]) > allowance:
                    stop = "spending_guard"
                    break
                sent += 1
                prefix = f"{sent:04}"
                body_sha = digest(payload)
                save(dest / (prefix + ".request"), dict(body=payload, hash=body_sha, id=row["id"]))
                guard.pending = payload
                start = perf_counter()
                reply = send[family(payload["model"])](payload)
                latency = perf_counter() - start
                with (dest / (prefix + ".response-body")).open("xb") as original:
                    original.write(reply.content)
                raw = reply.json()
                save(
                    dest / (prefix + ".response"),
                    dict(
                        raw=raw,
                        latency=latency,
                        body_hash=body_sha,
                        request_id=request_id(reply),
                    ),
                )
                seen.add(receipt_id(raw, payload["model"], seen))
                cost = cost_of(raw, payload["model"], row["input_bound"])
                spent += cost
                accounted += 1
                require(spent <= allowance, "accounting breach")
                outcome, text = ending(raw, payload)
                if outcome == "completed":
                    texts[row["id"]] = text
                save(
                    dest / (prefix + ".event"),
                    dict(cost=str(cost), model_latency=latency, outcome=outcome, text=text),
                )
                ends[outcome] += 1
        if stop is None:
            require(ends.total() == len(bodies), "final reconciliation")
    except BaseException as exc:
        failure = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
        if (refused := getattr(exc, "response", None)) is not None:
            with (dest / f"{sent:04}.response-body").open("xb") as original:
                original.write(refused.content)
            save(
                dest / "provider-error.json",
                dict(
                    status=refused.status_code,
                    body=refused.text[:4000],
                    request_id=request_id(refused),
                ),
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
                ends=dict(ends),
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
        choices=sorted(set(RATES.values())),
    )
    parser.add_argument("--confirm-credit-and-project-limits", action="store_true", required=True)
    args = parser.parse_args()
    require(args.confirm_current_standard_rates == RATES[args.scope], "rates for this scope")
    acquire(args.scope, args.approval, args.reviewed_revision, args.cap_usd)
