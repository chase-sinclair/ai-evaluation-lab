"""Read-only replay and scoring of a sealed workflow-decomposition run.

The replay re-derives every stage-2 body from the sealed stage-1 text and re-prices every
receipt. Arm C is materialized here by running the policy engine on each sealed extraction.
"""

import argparse
import hashlib
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import median

from eval_lab.core.hashes import canonical, digest
from experiments.model_context.accounting import charge

from .cases import load
from .grader import (
    Parsed,
    exposure,
    extraction_diff,
    grade,
    hybrid,
    parse_audit,
    parse_facts,
)
from .proposal import MODELS

ARMS = ("A", "B", "C", "D")
TELEMETRY = ("kind", "cost", "seconds", "input", "output", "reasoning")
# Calls whose cost and serial latency each arm incurs.
ARM_CALLS = {"A": ("A",), "B": ("X", "B"), "C": ("X",), "D": ("A", "D")}
PAIRS = {
    # Pre-registered primary contrast, within each model: hybrid against monolith.
    "C_vs_A": ("A", "C"),
    "B_vs_A": ("A", "B"),
    "C_vs_B": ("B", "C"),
    "D_vs_A": ("A", "D"),
}
CROSS = {
    # Budget hybrid against the frontier model's single-call arms.
    "luna-C_vs_sol-A": (("sol", "A"), ("luna", "C")),
    "luna-C_vs_sol-D": (("sol", "D"), ("luna", "C")),
}


def require(test, message):
    if not test:
        raise ValueError(message)


def primary_verdict(c_by_draw: list[int], a_by_draw: list[int], cases: int) -> str:
    """One model's primary result, under the ceiling rule amended before the evaluation freeze.

    Held: C beats A in every draw. Inconclusive at the ceiling: every draw where C does not beat
    A is a tie with A at no fewer than `cases - 1` correct, so C had at most one case to gain.
    Not held: anything else, including any draw where C scores below A.
    """
    pairs = list(zip(c_by_draw, a_by_draw, strict=True))
    if pairs and all(c > a for c, a in pairs):
        return "held"
    if pairs and all(c > a or (c == a and a >= cases - 1) for c, a in pairs):
        return "inconclusive_ceiling"
    return "not_held"


def overall_verdict(by_model: dict[str, str]) -> str:
    """Held only if held for every model; not held if any model is not held."""
    values = set(by_model.values())
    if values == {"held"}:
        return "held"
    return "not_held" if "not_held" in values else "inconclusive_ceiling"


def load_json(path: Path):
    return json.loads(path.read_bytes())


def replay(folder: Path, scope: str, frozen=None):
    """Verify the sealed ledger. Return per-request outcomes and telemetry, keyed by row ID."""
    from scripts import acquire_workflow_decomposition as run

    if frozen is None and scope not in run.APPROVALS and scope in run.RETIRED:
        revision = run.RETIRED[scope][3]
        raise ValueError(f"{scope} was sent from {revision}; replay it at that revision")
    plan, bodies = frozen or run.preflight(scope, run.APPROVALS[scope][0])
    cases = {c.id: c for c in load(plan["split"])}
    seal = load_json(folder / "seal.json")
    hashes = {
        f.name: hashlib.sha256(f.read_bytes()).hexdigest()
        for f in folder.iterdir()
        if f.name != "seal.json"
    }
    require(hashes == seal["files"] and digest(hashes) == seal["ledger_hash"], "ledger integrity")
    require(load_json(folder / "plan.json")["digest"] == digest(plan), "proposal identity")
    outcomes, texts, seen = {}, {}, set()
    spent = Decimal(0)
    i = skips = 0
    halted = False
    stopped = seal["stop"] is not None or seal["failure"] is not None
    for row, frozen_body in zip(plan["requests"], bodies, strict=True):
        key = row["id"]
        if halted:
            outcomes[key] = {"kind": "unsent"}
            continue
        if row["stage"] == 1:
            payload = frozen_body
        else:
            payload, reason = run.stage_two(row, cases[row["case"]], texts)
            skip = folder / f"skip-{key}.json"
            if payload is None:
                if skip.exists():
                    require(load_json(skip) == dict(id=key, reason=reason), "skip")
                    outcomes[key] = {"kind": "skipped", "reason": reason}
                    skips += 1
                else:
                    # A stopped or failed run ends before recording later skips.
                    require(stopped and i == seal["requests_attempted"], "missing skip")
                    halted = True
                    outcomes[key] = {"kind": "unsent"}
                continue
            require(not skip.exists(), "unexpected skip")
        if i == seal["requests_attempted"]:
            require(stopped, "unsent request")
            halted = True
            outcomes[key] = {"kind": "unsent"}
            continue
        i += 1
        outcomes[key] = {"kind": "interrupted"}
        prefix = folder / f"{i:03}"
        body_sha = digest(payload)
        require(
            load_json(prefix.with_suffix(".request")) == dict(body=payload, hash=body_sha, id=key)
            and load_json(prefix.with_suffix(".request-body")) == payload,
            "request binding",
        )
        event_path = prefix.with_suffix(".event")
        if not event_path.exists():
            # Only the last request of a failed run lacks an event. If its receipt was priced
            # before the failure, the dispatcher accounted it, so the replay does too.
            require(i == seal["requests_attempted"] and seal["failure"] is not None, "event")
            halted = True
            if prefix.with_suffix(".response").exists():
                try:
                    raw = load_json(prefix.with_suffix(".response"))["raw"]
                    rid = raw.get("id")
                    if isinstance(rid, str) and rid.startswith("resp_") and rid not in seen:
                        spent += charge(raw, payload["model"], row["input_bound"])
                except (ValueError, KeyError, TypeError):
                    pass
            continue
        raw = load_json(prefix.with_suffix(".response-body"))
        receipt = load_json(prefix.with_suffix(".response"))
        require(
            receipt["raw"] == raw and receipt["body_hash"] == body_sha and raw["id"] not in seen,
            "response identity",
        )
        seen.add(raw["id"])
        cost = charge(raw, payload["model"], row["input_bound"])
        spent += cost
        event = load_json(event_path)
        require(
            Decimal(event["cost"]) == cost and event["model_latency"] == receipt["latency"],
            "event accounting",
        )
        u = raw["usage"]
        telemetry = dict(
            cost=cost,
            seconds=receipt["latency"],
            input=u["input_tokens"],
            output=u["output_tokens"],
            reasoning=u["output_tokens_details"]["reasoning_tokens"],
            cache_read=u["input_tokens_details"]["cached_tokens"],
            served=raw["model"],
        )
        if event["outcome"] == "output_exhaustion":
            require(run.exhausted(raw, payload), "exhaustion evidence")
            outcomes[key] = {"kind": "output_exhaustion", **telemetry}
            continue
        require(
            raw["status"] == "completed" and event["text"] == run.output_text(raw), "completion"
        )
        texts[key] = event["text"]
        outcomes[key] = {"kind": "completed", "text": event["text"], **telemetry}
    require(
        i == seal["requests_attempted"]
        and skips == seal["skipped"]
        and spent == Decimal(seal["accounted_usd"]),
        "seal counts",
    )
    return plan, outcomes


def text_of(end: dict) -> str | None:
    return end["text"] if end["kind"] == "completed" else None


def failure_of(end: dict, parsed: Parsed) -> Parsed:
    """A call that did not complete fails with its terminal kind or skip reason."""
    if end["kind"] == "completed":
        return parsed
    return Parsed(None, end.get("reason", end["kind"]))


def score(plan: dict, outcomes: dict) -> dict:
    """Grade every arm of every unit. Upstream failures propagate as failures."""
    cases = {c.id: c for c in load(plan["split"])}
    units = {}
    for row in plan["requests"]:
        units.setdefault(row["unit"], row)
    graded = {}
    for unit, row in units.items():
        case = cases[row["case"]]
        ends = {c: outcomes[f"{unit}-{c}"] for c in ("A", "X", "D", "B")}

        a = failure_of(ends["A"], parse_audit(text_of(ends["A"])))
        facts = failure_of(ends["X"], parse_facts(text_of(ends["X"])))
        c = (
            hybrid(facts.value, case.metadata)
            if facts.value is not None
            else Parsed(None, "upstream_" + facts.failure)
        )
        parsed = {
            "A": a,
            "B": failure_of(ends["B"], parse_audit(text_of(ends["B"]))),
            "C": c,
            "D": failure_of(ends["D"], parse_audit(text_of(ends["D"]))),
        }
        arms = {}
        for arm, p in parsed.items():
            arms[arm] = grade(p, case.expected) | {
                "exposure": exposure(p.value, case.expected),
                "output": p.value.model_dump(mode="json") if p.value is not None else None,
            }
        diff = extraction_diff(facts.value, case.gold_facts) if facts.value is not None else None
        graded[unit] = dict(
            case=row["case"],
            model=row["model"],
            draw=row["draw"],
            bucket=case.bucket,
            arms=arms,
            extraction_diff=diff,
            extraction_equivalent=facts.value is not None and arms["C"]["strict"],
            calls={
                k: {
                    f: v.get(f) for f in ("kind", "cost", "seconds", "input", "output", "reasoning")
                }
                for k, v in ends.items()
            },
        )
    return graded


def money(value: Decimal) -> str:
    return f"{value:.6f}" if value % Decimal("0.01") else f"{value:.2f}"


def summarize(graded: dict, draws: int) -> dict:
    cells = {}
    for model in MODELS:
        units = [g for g in graded.values() if g["model"] == model]
        for arm in ARMS:
            rows = [u["arms"][arm] | {"unit": u} for u in units]
            per_draw = [
                sum(r["financial"] for r in rows if r["unit"]["draw"] == d)
                for d in range(1, draws + 1)
            ]
            cost = sum(
                (u["calls"][c]["cost"] or Decimal(0) for u in units for c in ARM_CALLS[arm]),
                Decimal(0),
            )
            seconds = [
                sum(u["calls"][c]["seconds"] or 0 for c in ARM_CALLS[arm])
                for u in units
                if all(u["calls"][c]["kind"] == "completed" for c in ARM_CALLS[arm])
            ]
            correct = sum(r["financial"] for r in rows)
            cells[f"{model}-{arm}"] = dict(
                units=len(rows),
                financial_by_draw=per_draw,
                financial=correct,
                strict=sum(r["strict"] for r in rows),
                decision=sum(r["decision"] for r in rows),
                failures=dict(Counter(r["failure"] for r in rows if r["failure"])),
                errors=dict(Counter(r["error"] for r in rows if r["error"])),
                overpaid_usd=money(sum((r["exposure"]["overpaid"] for r in rows), Decimal(0))),
                underpaid_usd=money(sum((r["exposure"]["underpaid"] for r in rows), Decimal(0))),
                withheld_usd=money(sum((r["exposure"]["withheld"] for r in rows), Decimal(0))),
                usage_cost_usd=money(cost),
                usd_per_financially_correct=money(cost / correct) if correct else None,
                median_serial_seconds=median(seconds) if seconds else None,
                by_bucket=dict(
                    sorted(
                        Counter(r["unit"]["bucket"] for r in rows if r["financial"]).items(),
                        key=lambda kv: str(kv[0]),
                    )
                ),
            )
    paired = {}

    index = {(g["case"], g["draw"], g["model"]): g for g in graded.values()}

    def pair(base, comp):
        counts = Counter()
        for (case, draw, model), b in index.items():
            c = index.get((case, draw, comp[0]))
            if model != base[0] or c is None:
                continue
            x, y = b["arms"][base[1]]["financial"], c["arms"][comp[1]]["financial"]
            counts["gain" if y and not x else "loss" if x and not y else "tie"] += 1
        return dict(counts)

    for model in MODELS:
        for label, (base, comp) in PAIRS.items():
            paired[f"{model}:{label}"] = pair((model, base), (model, comp))
    for label, (base, comp) in CROSS.items():
        paired[label] = pair(base, comp)

    critique = {}
    mechanism = {}
    for model in MODELS:
        units = [g for g in graded.values() if g["model"] == model]
        t = Counter()
        m = Counter()
        for u in units:
            a, d = u["arms"]["A"], u["arms"]["D"]
            if a["failure"] and d["financial"]:
                t["fix_from_failure"] += 1
            elif d["financial"] and not a["financial"]:
                t["fix"] += 1
            elif a["financial"] and not d["financial"]:
                t["regression"] += 1
            elif a["financial"]:
                t["both_right"] += 1
            else:
                t["both_wrong"] += 1
            extraction = "facts_equivalent" if u["extraction_equivalent"] else "facts_wrong"
            m[f"{extraction}|B_{'right' if u['arms']['B']['financial'] else 'wrong'}"] += 1
        critique[model] = dict(t)
        mechanism[model] = dict(m)
    fields = {
        model: dict(
            Counter(
                f
                for g in graded.values()
                if g["model"] == model and g["extraction_diff"]
                for f in g["extraction_diff"]
            )
        )
        for model in MODELS
    }
    complete = {
        model: all(len(cells[f"{model}-{a}"]["financial_by_draw"]) == draws for a in ARMS)
        for model in MODELS
    }
    cases = len({g["case"] for g in graded.values()})
    primary = {
        model: primary_verdict(
            cells[f"{model}-C"]["financial_by_draw"],
            cells[f"{model}-A"]["financial_by_draw"],
            cases,
        )
        if complete[model]
        else "not_held"
        for model in MODELS
    }
    overall = overall_verdict(primary)
    luna_c, sol_a = cells["luna-C"], cells["sol-A"]
    luna_cost, sol_cost = Decimal(luna_c["usage_cost_usd"]), Decimal(sol_a["usage_cost_usd"])
    return dict(
        cells=cells,
        paired=paired,
        critique_transitions=critique,
        extraction_vs_adjudication=mechanism,
        extraction_field_errors=fields,
        primary_criterion=dict(
            rule="Within each model, arm C financial-correct count exceeds arm A in every draw.",
            ceiling_rule=(
                "A model is inconclusive at the ceiling when every draw where C does not exceed "
                f"A is a tie with A at {cases - 1} or more of {cases} correct."
            ),
            by_model=primary,
            verdict=overall,
            held=overall == "held",
        ),
        # Pre-registered headline secondary. Descriptive: it carries no pass or fail criterion.
        headline_secondary=dict(
            comparison="luna arm C (extraction plus code) against sol arm A (one call)",
            luna_C_financial=luna_c["financial"],
            sol_A_financial=sol_a["financial"],
            paired=paired["luna-C_vs_sol-A"],
            luna_C_usage_cost_usd=luna_c["usage_cost_usd"],
            sol_A_usage_cost_usd=sol_a["usage_cost_usd"],
            luna_C_usd_per_financially_correct=luna_c["usd_per_financially_correct"],
            sol_A_usd_per_financially_correct=sol_a["usd_per_financially_correct"],
            cost_ratio_luna_C_to_sol_A=(f"{luna_cost / sol_cost:.4f}" if sol_cost else None),
        ),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--scope", required=True)
    args = parser.parse_args()
    plan, outcomes = replay(args.folder, args.scope)
    report = summarize(score(plan, outcomes), plan["draws"])
    print(canonical(report))


if __name__ == "__main__":
    main()
