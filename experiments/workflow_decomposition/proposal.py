"""Freeze the workflow-decomposition proposal for one scope. No network transport.

Each unit is one case, model and draw, sent as four calls in a fixed order:

- A, the monolith, and X, the extractor, have exact frozen bodies.
- D, the self-critique, embeds A's output text. B, the LLM adjudicator, embeds X's facts once
  they pass strict validation. Their bodies are a pure function of the frozen code and the
  sealed upstream text, so the manifest binds a template hash and an input bound instead.

Arm C runs the policy engine on X's facts offline and sends nothing.
"""

import argparse
import gzip
import hashlib
import json
from decimal import Decimal
from pathlib import Path
from random import Random

from eval_lab.core.hashes import canonical, digest
from experiments.finops_sql.v3.proposal import OUTPUT
from experiments.model_context.proposal import PRICES, PRICING_DATE, PRICING_SOURCE

from . import prompts
from .cases import load
from .grader import parse_facts

HERE = Path(__file__).parent
REPO = HERE.parents[1]
MODELS = {"luna": "gpt-6-luna", "sol": "gpt-6.1-sol"}
CALLS = ("A", "X", "D", "B")
UPSTREAM = {"D": "A", "B": "X"}
# Extra input bytes a stage-2 body may carry beyond its template. Larger upstream text is
# not sent and is recorded as an oversize skip.
EMBED_ALLOWANCE = 16_000
SCOPES = {
    "development": dict(split="development", draws=1, seed=8001, cap=Decimal("2.00")),
    "evaluation": dict(split="evaluation", draws=3, seed=8008, cap=Decimal("15.00")),
}
SOURCES = [
    "experiments/workflow_decomposition/__init__.py",
    "experiments/workflow_decomposition/schema.py",
    "experiments/workflow_decomposition/policy_engine.py",
    "experiments/workflow_decomposition/cases.py",
    "experiments/workflow_decomposition/prompts.py",
    "experiments/workflow_decomposition/grader.py",
    "experiments/workflow_decomposition/proposal.py",
    "experiments/workflow_decomposition/analysis.py",
    "experiments/workflow_decomposition/facts.md",
    "experiments/workflow_decomposition/policy.md",
    "experiments/workflow_decomposition/protocol.md",
    "experiments/workflow_decomposition/dev_cases.yaml",
    "experiments/workflow_decomposition/eval_cases.yaml",
    "experiments/model_context/accounting.py",
    "experiments/model_context/proposal.py",
]


def name(scope: str) -> str:
    return f"redwood-workflow-{scope}-r1"


def frozen_dir(scope: str) -> Path:
    return HERE / "proposals" / f"{scope}-r1"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def reserve(model: str, input_bound: int) -> Decimal:
    """Worst case for one request: every input byte priced as a cache write, full output."""
    p = PRICES[model]
    return (Decimal(p["30m_write"]) * input_bound + Decimal(p["output"]) * OUTPUT) / 1_000_000


def bound(payload: dict) -> int:
    return len(canonical(payload).encode()) + 256


def template(case, model: str, call: str) -> dict:
    """Stage-2 body with an empty upstream, for hashing and bounding."""
    if call == "D":
        return prompts.critique(case, model, "")
    return prompts.adjudicate(case, model, {})


def materialize(case, model: str, call: str, upstream_text: str | None) -> tuple[dict | None, str]:
    """The exact stage-2 body, or None and the reason it is not sent."""
    if not upstream_text:
        return None, "upstream_no_output"
    if call == "D":
        return prompts.critique(case, model, upstream_text), ""
    facts = parse_facts(upstream_text)
    if facts.value is None:
        return None, "upstream_" + facts.failure
    return prompts.adjudicate(case, model, facts.value.model_dump(mode="json")), ""


def build(scope: str) -> tuple[dict, list[dict]]:
    """Plan rows in send order, and bodies: exact for stage 1, templates for stage 2."""
    spec = SCOPES[scope]
    cases = {c.id: c for c in load(spec["split"])}
    models = list(MODELS)
    rows, bodies = [], []
    worst = {f"{m}-{c}": Decimal(0) for m in models for c in CALLS}
    for draw in range(1, spec["draws"] + 1):
        order = sorted(cases)
        Random(spec["seed"] * 10 + draw).shuffle(order)
        for i, key in enumerate(order):
            for model in models[i % 2 :] + models[: i % 2]:
                unit = f"{key}-{model}-{draw}"
                for call in CALLS:
                    if call in UPSTREAM:
                        payload = template(cases[key], MODELS[model], call)
                        limit = bound(payload) + EMBED_ALLOWANCE
                    else:
                        payload = {
                            "A": prompts.monolith,
                            "X": prompts.extract,
                        }[call](cases[key], MODELS[model])
                        limit = bound(payload)
                    cost = reserve(MODELS[model], limit)
                    worst[f"{model}-{call}"] += cost
                    rows.append(
                        dict(
                            id=f"{unit}-{call}",
                            unit=unit,
                            case=key,
                            model=model,
                            draw=draw,
                            call=call,
                            stage=2 if call in UPSTREAM else 1,
                            upstream=f"{unit}-{UPSTREAM[call]}" if call in UPSTREAM else None,
                            body_hash=digest(payload),
                            input_bound=limit,
                            worst_case_usd=str(cost),
                        )
                    )
                    bodies.append(payload)
    expected = len(cases) * len(models) * spec["draws"] * len(CALLS)
    if len(rows) != expected or len({r["id"] for r in rows}) != expected:
        raise ValueError("request inventory")
    plan = {
        "version": name(scope),
        "scope": scope,
        "split": spec["split"],
        "result_directory": "results/" + name(scope),
        "design": "docs/experiment08_workflow_decomposition_design.md",
        "models": MODELS,
        "calls": list(CALLS),
        "stage_two_upstream": UPSTREAM,
        "stage_two_rule": (
            "D embeds A's output text when A completed with text. B embeds X's facts, "
            "re-serialized canonically, when they pass strict validation. Otherwise the call "
            "is not sent and is recorded as a skip."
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
