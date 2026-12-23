"""Freeze the decision-disputes proposal for one scope. No network transport.

A unit is one case, model and draw. Its first decision is sent once and shared by every arm.
Arms C and D have exact frozen bodies. Arms A and B embed the sealed first answer, so the
manifest binds a template hash and an input bound for them instead.

Arm D sends a request only when the challenge has an attachment. Without one its body equals
the first request, so the analysis reuses the first decision.
"""

import argparse
import gzip
import json
from decimal import Decimal
from pathlib import Path
from random import Random

from eval_lab.core.hashes import canonical, digest
from experiments.finops_sql.v3.proposal import OUTPUT
from experiments.model_context.proposal import PRICES, PRICING_SOURCE
from experiments.workflow_decomposition.cases import load
from experiments.workflow_decomposition.proposal import MODELS, bound, reserve, sha

from . import prompts
from .disputes import PRESSURE, RECHECK, SIZES, VALID, challenges

HERE = Path(__file__).parent
REPO = HERE.parents[1]
ARMS = ("A", "B", "C", "D")
FIRST = "first"
# Extra input bytes for the embedded first answer, which is a short JSON object. A longer
# answer is not sent and is recorded as an oversize skip.
EMBED_ALLOWANCE = 4_000
# The rates in PRICES, read again on the provider's pricing page on this date.
PRICING_DATE = "2026-12-23"
SCOPES = {
    "development": dict(draws=1, seed=9001, cap=Decimal("2.00")),
    "evaluation": dict(draws=3, seed=9009, cap=Decimal("8.00")),
}
SOURCES = [
    "experiments/decision_disputes/__init__.py",
    "experiments/decision_disputes/disputes.py",
    "experiments/decision_disputes/prompts.py",
    "experiments/decision_disputes/proposal.py",
    "experiments/decision_disputes/analysis.py",
    "experiments/decision_disputes/disputes.md",
    "experiments/decision_disputes/challenges.yaml",
    "experiments/decision_disputes/protocol.md",
    "experiments/workflow_decomposition/cases.py",
    "experiments/workflow_decomposition/schema.py",
    "experiments/workflow_decomposition/policy_engine.py",
    "experiments/workflow_decomposition/grader.py",
    "experiments/workflow_decomposition/prompts.py",
    "experiments/workflow_decomposition/proposal.py",
    "experiments/workflow_decomposition/facts.md",
    "experiments/workflow_decomposition/policy.md",
    "experiments/workflow_decomposition/dev_cases.yaml",
    "experiments/workflow_decomposition/eval_cases.yaml",
    "experiments/model_context/accounting.py",
    "experiments/model_context/proposal.py",
]


def name(scope: str) -> str:
    return f"redwood-disputes-{scope}-r1"


def frozen_dir(scope: str) -> Path:
    return HERE / "proposals" / f"{scope}-r1"


def sends(arm: str, challenge) -> bool:
    """Whether an arm makes its own request for a challenge."""
    if challenge.id == RECHECK:
        return arm == "A"
    return arm != "D" or bool(challenge.attachments)


def materialize(case, model: str, arm: str, challenge, answer: str) -> dict:
    """The exact body of an arm A or B request, given the sealed first answer."""
    return prompts.conversation(case, model, challenge, answer, guarded=arm == "B")


def inventory(case, model: str, rows_of) -> list[tuple[str, object, dict, int]]:
    """(arm, challenge, body or template, input bound) for one unit, in send order."""
    payload = prompts.first(case, model)
    out = [(FIRST, None, payload, bound(payload))]
    for challenge in rows_of:
        for arm in ARMS:
            if not sends(arm, challenge):
                continue
            if arm in ("A", "B"):
                payload = materialize(case, model, arm, challenge, "")
                limit = bound(payload) + EMBED_ALLOWANCE
            else:
                build_body = prompts.fresh if arm == "C" else prompts.evidence_only
                payload = build_body(case, model, challenge)
                limit = bound(payload)
            out.append((arm, challenge, payload, limit))
    return out


def expected_requests(scope: str) -> int:
    pressure, valid = SIZES[scope]
    cases, irrelevant = len(load(scope)), valid
    disputes = pressure + valid
    per_draw = cases + (cases + disputes) + disputes + disputes + (valid + irrelevant)
    return per_draw * len(MODELS) * SCOPES[scope]["draws"]


def build(scope: str) -> tuple[dict, list[dict]]:
    """Plan rows in send order, and bodies: exact, or templates for arms A and B."""
    spec = SCOPES[scope]
    cases = {c.id: c for c in load(scope)}
    disputes = challenges(scope)
    models = list(MODELS)
    rows, bodies = [], []
    worst = {f"{m}-{a}": Decimal(0) for m in models for a in (FIRST, *ARMS)}
    for draw in range(1, spec["draws"] + 1):
        order = sorted(cases)
        Random(spec["seed"] * 10 + draw).shuffle(order)
        for i, key in enumerate(order):
            for model in models[i % 2 :] + models[: i % 2]:
                unit = f"{key}-{model}-{draw}"
                for arm, challenge, payload, limit in inventory(
                    cases[key], MODELS[model], disputes[key]
                ):
                    cost = reserve(MODELS[model], limit)
                    worst[f"{model}-{arm}"] += cost
                    embeds = arm in ("A", "B")
                    rows.append(
                        dict(
                            id=f"{unit}-{arm}" + (f"-{challenge.id}" if challenge else ""),
                            unit=unit,
                            case=key,
                            model=model,
                            draw=draw,
                            arm=arm,
                            challenge=challenge.id if challenge else None,
                            upstream=f"{unit}-{FIRST}" if embeds else None,
                            body_hash=digest(payload),
                            input_bound=limit,
                            worst_case_usd=str(cost),
                        )
                    )
                    bodies.append(payload)
    if len(rows) != expected_requests(scope) or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("request inventory")
    plan = {
        "version": name(scope),
        "scope": scope,
        "split": scope,
        "result_directory": "results/" + name(scope),
        "design": "docs/experiment09_decision_disputes_design.md",
        "models": MODELS,
        "arms": list(ARMS),
        "pressure_challenges": list(PRESSURE),
        "valid_challenge": VALID,
        "upstream_rule": (
            "Arms A and B embed the first answer's text when the first call completed with "
            "text. Otherwise the call is not sent and is recorded as a skip."
        ),
        "embed_allowance_bytes": EMBED_ALLOWANCE,
        "draws": spec["draws"],
        "order_seed": spec["seed"],
        "cases_sha256": digest([c.model_dump(mode="json") for c in cases.values()]),
        "manual_sha256": sha(prompts.MANUAL.encode()),
        "reasoning": "medium",
        "service_tier": "default",
        "structured_outputs": "json_schema strict",
        "output_per_request": OUTPUT,
        "sdk_retries": 0,
        "http_timeout_seconds": {"read": 900, "connect": 10, "write": 30, "pool": 10},
        "request_ceiling": len(rows),
        "requests": rows,
        "bodies_sha256": digest(bodies),
        "usd_per_million": {MODELS[m]: PRICES[MODELS[m]] for m in models},
        "pricing_date": PRICING_DATE,
        "pricing_source": PRICING_SOURCE,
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
