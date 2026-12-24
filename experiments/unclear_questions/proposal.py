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

from . import prompts
from .pairs import SIDES, load
from .prompts import CHEAP, MODELS, PROMPTS, is_claude

HERE = Path(__file__).parent
REPO = HERE.parents[1]
REVIEW = "review"
# Extra input bytes for the embedded query. A longer query is not reviewed and goes to a person.
EMBED_ALLOWANCE = 16_000
PRICES = {m: (claude if is_claude(m) else gpt).PRICES[m] for m in MODELS.values()}
# The rates in PRICES, read again on both providers' pricing pages on this date.
PRICING_DATE = "2026-12-24"
SCOPES = {"pilot": dict(draws=1, seed=10101, cap=Decimal("2.00"), pairs=8)}
SOURCES = [
    "experiments/unclear_questions/__init__.py",
    "experiments/unclear_questions/pairs.yaml",
    "experiments/unclear_questions/pairs.py",
    "experiments/unclear_questions/keys.json",
    "experiments/unclear_questions/keys.py",
    "experiments/unclear_questions/prompts.py",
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
]


def name(scope: str) -> str:
    return f"meridian-unclear-{scope}-r1"


def frozen_dir(scope: str) -> Path:
    return HERE / "proposals" / f"{scope}-r1"


def bound(payload: dict) -> int:
    """No tokenizer yields more tokens than bytes, plus a small allowance for framing."""
    return len(canonical(payload).encode()) + 256


def reserve(model: str, limit: int) -> Decimal:
    return (claude if is_claude(model) else gpt).reserve(model, limit)


def expected_requests(scope: str) -> int:
    questions = SCOPES[scope]["pairs"] * len(SIDES) * SCOPES[scope]["draws"]
    return questions * (len(MODELS) * len(PROMPTS) + len(CHEAP))


def build(scope: str) -> tuple[dict, list[dict]]:
    """Plan rows in send order, and bodies: exact, or templates for reviews."""
    spec, pairs = SCOPES[scope], load(scope)
    cells = [(m, p) for p in PROMPTS for m in MODELS]
    rows, bodies = [], []
    worst = {f"{m}-{p}": Decimal(0) for m, p in cells} | {REVIEW: Decimal(0)}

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
        "result_directory": "results/" + name(scope),
        "design": "docs/experiment10_unclear_questions_design.md",
        "models": MODELS,
        "prompts": list(PROMPTS),
        "added_sentence": prompts.ASK,
        "review_rule": (
            "The stronger model reviews each low-cost answer to the plain prompt that contains a "
            "query. Other answers have nothing to review and are recorded as skips."
        ),
        "embed_allowance_bytes": EMBED_ALLOWANCE,
        "draws": spec["draws"],
        "order_seed": spec["seed"],
        "effort": "medium",
        "openai_service_tier": "default",
        "claude_thinking": "adaptive",
        "claude_inference_geo": "global",
        "structured_outputs": "json_schema",
        "output_per_request": OUTPUT,
        "sdk_retries": 0,
        "http_timeout_seconds": {"read": 900, "connect": 10, "write": 30, "pool": 10},
        "request_ceiling": len(rows),
        "requests": rows,
        "bodies_sha256": digest(bodies),
        "usd_per_million": PRICES,
        "pricing_date": PRICING_DATE,
        "pricing_source": [gpt.PRICING_SOURCE, claude.PRICING_SOURCE],
        "worst_case_by_cell_usd": {k: str(v) for k, v in worst.items()},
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
