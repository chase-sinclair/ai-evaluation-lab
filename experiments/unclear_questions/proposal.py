"""Freeze the unclear-questions proposal for one scope. No network transport.

Every answer request has an exact frozen body. A review embeds the query it reviews, so the
manifest binds a template hash and an input bound for it instead.
"""

import argparse
import gzip
import json
from decimal import Decimal
from pathlib import Path
from random import Random

from eval_lab.core.hashes import canonical, digest
from experiments.claude_context import proposal as claude
from experiments.finops_sql.v3.proposal import OUTPUT
from experiments.model_context import proposal as gpt
from experiments.model_context.proposal import sha
from experiments.workflow_decomposition import gold_check as google

from . import outside, prompts
from .pairs import SIDES, load
from .prompts import CHEAP, MODELS, PROMPTS, family

HERE = Path(__file__).parent
REPO = HERE.parents[1]
REVIEW = "review"
# Extra input bytes for the embedded query. A longer query is not reviewed and goes to a person.
EMBED_ALLOWANCE = 16_000
CHECK = "check"
PROVIDERS = {"openai": gpt, "anthropic": claude}
PRICES = {m: PROVIDERS[family(m)].PRICES[m] for m in MODELS.values()} | {
    google.MODEL: {k: str(v) for k, v in google.RATES.items()}
}
# The rates in PRICES, read again on all three providers' pages on this date.
PRICING_DATE = "2026-12-24"
# The outside check reads the evaluation pairs. The evaluation is frozen only after it.
SCOPES = {
    "pilot": dict(split="pilot", draws=1, seed=10101, cap=Decimal("2.00"), pairs=8),
    "outside": dict(split="evaluation", draws=1, seed=10105, cap=Decimal("6.00"), pairs=24),
    "evaluation": dict(split="evaluation", draws=3, seed=10109, cap=Decimal("6.00"), pairs=24),
}
SOURCES = [
    "experiments/unclear_questions/__init__.py",
    "experiments/unclear_questions/pairs.yaml",
    "experiments/unclear_questions/pairs.py",
    "experiments/unclear_questions/keys.json",
    "experiments/unclear_questions/keys.py",
    "experiments/unclear_questions/prompts.py",
    "experiments/unclear_questions/outside.py",
    "experiments/unclear_questions/proposal.py",
    "experiments/unclear_questions/analysis.py",
    "experiments/unclear_questions/protocol.md",
    "experiments/finops_sql/packages.py",
    "experiments/finops_sql/references.py",
    "experiments/finops_sql/schema.sql",
    "experiments/finops_sql/public/v1/dictionary.curated.json",
    "experiments/finops_sql/public/v1/metrics.md",
    "experiments/finops_sql/public/v1/joins.md",
    "experiments/finops_sql/public/v1/policy.md",
    "experiments/finops_sql/worker.py",
    "experiments/finops_sql/v3/worker.py",
    "experiments/finops_sql/v3/grading.py",
    "experiments/finops_sql/v3/Dockerfile",
    "experiments/finops_sql/v3/proposal.py",
    "experiments/model_context/accounting.py",
    "experiments/model_context/proposal.py",
    "experiments/claude_context/accounting.py",
    "experiments/claude_context/proposal.py",
    "experiments/workflow_decomposition/gold_check.py",
]


def name(scope: str) -> str:
    return f"meridian-unclear-{scope}-r1"


def frozen_dir(scope: str) -> Path:
    return HERE / "proposals" / f"{scope}-r1"


def bound(payload: dict) -> int:
    """No tokenizer yields more tokens than bytes, plus a small allowance for framing."""
    return len(canonical(payload).encode()) + 256


def reserve(model: str, limit: int) -> Decimal:
    if family(model) == "google":
        return google.reserve(limit)
    return PROVIDERS[family(model)].reserve(model, limit)


def expected_requests(scope: str) -> int:
    questions = SCOPES[scope]["pairs"] * len(SIDES) * SCOPES[scope]["draws"]
    each = 1 if scope == "outside" else len(MODELS) * len(PROMPTS) + len(CHEAP)
    return questions * each


def settings(scope: str) -> dict:
    if scope == "outside":
        return {
            "purpose": "Independent check of the evaluation questions and answers",
            "models": {CHECK: google.MODEL},
            "blinding": "the question and definitions only; no ID, kind, pair or pinned answer",
            "thinking_level": google.THINKING,
            "output_per_request": google.OUTPUT,
            "google_api_revision": google.API_REVISION,
        }
    return {
        "models": MODELS,
        "prompts": list(PROMPTS),
        "added_sentence": prompts.ASK,
        "review_rule": (
            "The stronger model reviews each low-cost answer to the plain prompt that contains a "
            "query. Other answers have nothing to review and are recorded as skips."
        ),
        "embed_allowance_bytes": EMBED_ALLOWANCE,
        "effort": "medium",
        "openai_service_tier": "default",
        "claude_thinking": "adaptive",
        "claude_inference_geo": "global",
        "output_per_request": OUTPUT,
    }


def build(scope: str) -> tuple[dict, list[dict]]:
    """Plan rows in send order, and bodies: exact, or templates for reviews."""
    spec = SCOPES[scope]
    pairs = load(spec["split"])
    cells = [(m, p) for p in PROMPTS for m in MODELS]
    rows, bodies = [], []
    worst = dict.fromkeys([f"{m}-{p}" for m, p in cells] + [REVIEW, CHECK], Decimal(0))

    def add(cell, payload, limit, **row):
        cost = reserve(payload["model"], limit)
        worst[cell] += cost
        rows.append(
            row | dict(body_hash=digest(payload), input_bound=limit, worst_case_usd=str(cost))
        )
        bodies.append(payload)

    for draw in range(1, spec["draws"] + 1):
        order = [(p, s) for p in sorted(pairs) for s in SIDES]
        Random(spec["seed"] * 10 + draw).shuffle(order)
        for i, (key, side) in enumerate(order):
            question = pairs[key].question(side)
            if scope == "outside":
                payload = outside.body(question)
                add(
                    CHECK,
                    payload,
                    bound(payload),
                    id=f"{key}-{side}-{CHECK}",
                    role=CHECK,
                    upstream=None,
                    pair=key,
                    side=side,
                    draw=draw,
                )
                continue
            k = i % len(cells)
            for model, prompt in cells[k:] + cells[:k]:
                row = dict(pair=key, side=side, model=model, prompt=prompt, draw=draw)
                answer_id = f"{key}-{side}-{model}-{prompt}-{draw}"
                payload = prompts.answer(question, model, prompt)
                add(
                    f"{model}-{prompt}",
                    payload,
                    bound(payload),
                    id=answer_id,
                    role="answer",
                    upstream=None,
                    **row,
                )
                if model in CHEAP and prompt == "plain":
                    template = prompts.review(question, "")
                    add(
                        REVIEW,
                        template,
                        bound(template) + EMBED_ALLOWANCE,
                        id=f"{answer_id}-{REVIEW}",
                        role=REVIEW,
                        upstream=answer_id,
                        **row,
                    )
    if len(rows) != expected_requests(scope) or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("request inventory")
    plan = {
        "version": name(scope),
        "scope": scope,
        "split": spec["split"],
        "result_directory": "results/" + name(scope),
        "design": "docs/experiment10_unclear_questions_design.md",
        **settings(scope),
        "draws": spec["draws"],
        "order_seed": spec["seed"],
        "structured_outputs": "json_schema",
        "sdk_retries": 0,
        "http_timeout_seconds": {"read": 900, "connect": 10, "write": 30, "pool": 10},
        "request_ceiling": len(rows),
        "requests": rows,
        "bodies_sha256": digest(bodies),
        "usd_per_million": {m: PRICES[m] for m in sorted({b["model"] for b in bodies})},
        "pricing_date": PRICING_DATE,
        "pricing_source": [gpt.PRICING_SOURCE, claude.PRICING_SOURCE, google.PRICING_SOURCE],
        "worst_case_by_cell_usd": {k: str(v) for k, v in worst.items() if v},
        "worst_case_reserve_usd": str(sum(worst.values())),
        "spending_guard": "send only if accounted spend plus this request's worst case <= cap",
        "proposed_cap_usd": str(spec["cap"]),
        "source_sha256": {
            n: sha((REPO / n).read_text(encoding="utf-8").replace("\r\n", "\n").encode())
            for n in SOURCES
        },
    }
    return plan, bodies


def write(scope: str, destination: Path | None = None) -> dict:
    destination = destination or frozen_dir(scope)
    plan, bodies = build(scope)
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "manifest.json").write_bytes(
        (json.dumps(plan | {"proposal_digest": digest(plan)}, indent=2) + "\n").encode()
    )
    with (
        (destination / "bodies.json.gz").open("xb") as out,
        gzip.GzipFile(filename="", fileobj=out, mode="wb", mtime=0) as archive,
    ):
        archive.write(canonical(bodies).encode())
    return plan


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("scope", choices=list(SCOPES))
    args = parser.parse_args()
    plan = write(args.scope)
    print(plan["request_ceiling"], plan["worst_case_reserve_usd"], digest(plan))
