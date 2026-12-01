"""Independent gold check of the evaluation cases by a model outside the matrix.

Claude wrote the manual, the cases and the hand derivations, so it cannot check them. This
module freezes one blinded request per evaluation case for `gemini-4-neon`. Each request
carries the manual and the claim exactly as arm A sees them, and nothing else. The model
returns its working, the claim facts and the decision.

Comparison is mechanical. Every disagreement goes to the owner with both derivations side
by side, and only the owner decides whether a gold answer changes.
"""

import argparse
import gzip
import hashlib
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

from pydantic import ValidationError

from eval_lab.core.hashes import canonical, digest
from eval_lab.providers.openai_adapter import parse_arguments

from . import prompts
from .cases import Case, load
from .grader import extraction_diff, hybrid
from .schema import AUDIT_SCHEMA, FACTS_SCHEMA, AuditOutput, ClaimFacts, Strict

HERE = Path(__file__).parent
REPO = HERE.parents[1]
NAME = "redwood-gold-check-r1"
FROZEN = HERE / "proposals" / "gold-check-r1"
MODEL = "gemini-4-neon"
URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
MODEL_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}"
API_REVISION = "2026-05-20"
THINKING = "high"
# Half of gemini-4-neon's documented 65,536-token foreground ceiling. It covers thinking
# and output, and keeps the per-request worst case low.
OUTPUT = 32_768
# Standard paid tier, USD per million tokens, effective December 1, 2026. Thinking is billed
# as output. Cached input is priced at the full input rate, which can only overstate cost.
RATES = {"input": Decimal("3.00"), "output": Decimal("15.00")}
PRICING_DATE = "2026-12-01"
PRICING_SOURCE = "https://aistudio.google.com/docs/pricing"
CAP = Decimal("10.00")
SOURCES = [
    "experiments/workflow_decomposition/gold_check.py",
    "experiments/workflow_decomposition/prompts.py",
    "experiments/workflow_decomposition/schema.py",
    "experiments/workflow_decomposition/cases.py",
    "experiments/workflow_decomposition/grader.py",
    "experiments/workflow_decomposition/policy_engine.py",
    "experiments/workflow_decomposition/facts.md",
    "experiments/workflow_decomposition/policy.md",
    "experiments/workflow_decomposition/eval_cases.yaml",
]

TASK = (
    "This is an independent check of a worked answer key. Read the employee note, the "
    "receipt and the claim metadata in the user message. First record the claim facts "
    "exactly as the definitions above require. Then apply the policy above to those facts, "
    "following the calculation procedure step by step with its rounding points, and give the "
    "decision under the output contract. In working, show each step and the amounts you used. "
    "Return one JSON object with the fields working, facts and decision."
)
SCHEMA = {
    "type": "object",
    "properties": {
        "working": {"type": "string", "description": "Each calculation step, in order"},
        "facts": FACTS_SCHEMA,
        "decision": AUDIT_SCHEMA,
    },
    "required": ["working", "facts", "decision"],
    "additionalProperties": False,
}


class GoldAnswer(Strict):
    working: str
    facts: ClaimFacts
    decision: AuditOutput


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def system() -> str:
    return prompts.MANUAL + "\n\n# Your task\n\n" + TASK


def body(case: Case) -> dict:
    """The blinded request: the claim and metadata only. No ID, gold or derivation."""
    user = {"claim": case.submission(), "claim_metadata": prompts.meta(case)}
    return {
        "model": MODEL,
        "system_instruction": system(),
        "input": canonical(user),
        "generation_config": {"thinking_level": THINKING, "max_output_tokens": OUTPUT},
        "response_format": {"type": "text", "mime_type": "application/json", "schema": SCHEMA},
        "store": False,
        "background": False,
        "stream": False,
    }


def bound(payload: dict) -> int:
    """Input bytes plus slack. A token is never shorter than one byte of UTF-8."""
    return len(canonical(payload).encode()) + 256


def reserve(input_bound: int) -> Decimal:
    return (RATES["input"] * input_bound + RATES["output"] * OUTPUT) / 1_000_000


def charge(raw: dict) -> tuple[Decimal, int, int]:
    """Usage-priced cost, billed input and billed output (thinking included)."""
    usage = raw.get("usage")
    if not isinstance(usage, dict):
        raise ValueError("usage missing")
    fields = ("total_input_tokens", "total_output_tokens", "total_thought_tokens", "total_tokens")
    values = {f: usage.get(f, 0 if f == "total_thought_tokens" else None) for f in fields}
    if not all(isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in values.values()):
        raise ValueError("usage fields")
    if usage.get("total_tool_use_tokens", 0) != 0:
        raise ValueError("tool use")
    billed_in = values["total_input_tokens"]
    billed_out = values["total_tokens"] - billed_in
    if billed_out < values["total_output_tokens"] + values["total_thought_tokens"]:
        raise ValueError("usage arithmetic")
    cost = (RATES["input"] * billed_in + RATES["output"] * billed_out) / 1_000_000
    return cost, billed_in, billed_out


def output_text(raw: dict) -> str:
    """Text of the last model output step. Thought steps are ignored."""
    steps = [s for s in raw.get("steps") or [] if isinstance(s, dict)]
    outputs = [s for s in steps if s.get("type") == "model_output"]
    if outputs:
        content = outputs[-1].get("content") or []
    else:
        content = raw.get("outputs") or []
    if isinstance(content, str):
        return content
    return "".join(
        c["text"]
        for c in content
        if isinstance(c, dict) and c.get("type") == "text" and isinstance(c.get("text"), str)
    )


def build() -> tuple[dict, list[dict]]:
    cases = load("evaluation")
    rows, bodies = [], []
    for case in sorted(cases, key=lambda c: c.id):
        payload = body(case)
        limit = bound(payload)
        rows.append(
            dict(
                id=f"{case.id}-gold",
                case=case.id,
                body_hash=digest(payload),
                input_bound=limit,
                worst_case_usd=str(reserve(limit)),
            )
        )
        bodies.append(payload)
    plan = {
        "version": NAME,
        "purpose": "Independent check of the E01-E36 gold facts and decisions",
        "result_directory": "results/" + NAME,
        "model": MODEL,
        "endpoint": URL,
        "api_revision": API_REVISION,
        "thinking_level": THINKING,
        "output_per_request": OUTPUT,
        "store": False,
        "draws": 1,
        "retries": 0,
        "http_timeout_seconds": {"read": 900, "connect": 10, "write": 30, "pool": 10},
        "blinding": "claim note, receipt and metadata only; no case ID, gold or derivation",
        "cases_sha256": digest([c.model_dump(mode="json") for c in cases]),
        "manual_sha256": sha(prompts.MANUAL.encode()),
        "request_ceiling": len(rows),
        "requests": rows,
        "bodies_sha256": digest(bodies),
        "usd_per_million": {k: str(v) for k, v in RATES.items()},
        "pricing_date": PRICING_DATE,
        "pricing_source": PRICING_SOURCE,
        "pricing_rule": "billed output = total_tokens - total_input_tokens, at the output rate",
        "worst_case_reserve_usd": str(sum(Decimal(r["worst_case_usd"]) for r in rows)),
        "spending_guard": "send only if accounted spend plus this request's worst case <= cap",
        "proposed_cap_usd": str(CAP),
        "adjudication": "the owner decides every disagreement; no model edits gold",
        "source_sha256": {
            n: sha((REPO / n).read_text(encoding="utf-8").replace("\r\n", "\n").encode())
            for n in SOURCES
        },
    }
    return plan, bodies


def write(destination: Path | None = None) -> dict:
    destination = destination or FROZEN
    plan, bodies = build()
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


def parse(text: str | None) -> tuple[GoldAnswer | None, str | None]:
    if not text:
        return None, "no_output"
    try:
        obj = parse_arguments(text)
    except (ValueError, TypeError):
        return None, "malformed_json"
    try:
        return GoldAnswer.model_validate(obj), None
    except ValidationError:
        return None, "schema_error"


def compare(case: Case, answer: GoldAnswer | None, failure: str | None) -> dict:
    """Mechanical comparison of one independent answer with the gold."""
    if answer is None:
        return dict(case=case.id, bucket=case.bucket, verdict="no_answer", failure=failure)
    gold = case.expected.key()
    theirs = answer.decision.key()
    facts_diff = extraction_diff(answer.facts, case.gold_facts)
    engine = hybrid(answer.facts, case.metadata)
    consistent = engine.value is not None and engine.value.key() == theirs
    if theirs == gold:
        verdict = "agree" if not facts_diff else "agree_decision_facts_differ"
    elif theirs[:2] == gold[:2]:
        verdict = "rule_tags_differ"
    elif facts_diff and consistent:
        verdict = "disagree_reading"
    elif not facts_diff:
        verdict = "disagree_application"
    else:
        verdict = "disagree_mixed"
    return dict(
        case=case.id,
        bucket=case.bucket,
        verdict=verdict,
        facts_diff=facts_diff,
        model_decision=answer.decision.model_dump(mode="json"),
        gold_decision=case.expected.model_dump(mode="json"),
        engine_on_model_facts=(
            engine.value.model_dump(mode="json") if engine.value is not None else engine.failure
        ),
        model_self_consistent=consistent,
    )


VERDICTS = {
    "agree": "Same facts and the same decision, amount and rules.",
    "agree_decision_facts_differ": "Same decision; some facts differ without changing it.",
    "rule_tags_differ": "Same decision and amount; the triggered rules differ.",
    "disagree_reading": "Different facts, and the policy engine on those facts gives the "
    "model's decision. The claim text or fact definitions read two ways.",
    "disagree_application": "Same facts, different decision. Either the hand derivation or "
    "the model applied a rule differently.",
    "disagree_mixed": "Different facts, and the model's decision does not follow from them.",
    "no_answer": "No valid answer.",
}


def review(folder: Path, frozen=None) -> dict:
    """Verify the sealed ledger, then compare every answer. Writes review.md for the owner."""
    from scripts import acquire_gold_check as run

    plan, bodies = frozen or run.preflight(run.APPROVAL[0])
    seal = json.loads((folder / "seal.json").read_text(encoding="utf-8"))
    hashes = {
        f.name: sha(f.read_bytes())
        for f in folder.iterdir()
        if f.name not in ("seal.json", "review.md")
    }
    if hashes != seal["files"] or digest(hashes) != seal["ledger_hash"]:
        raise ValueError("ledger integrity")
    if json.loads((folder / "plan.json").read_text(encoding="utf-8"))["digest"] != digest(plan):
        raise ValueError("proposal identity")
    cases = {c.id: c for c in load("evaluation")}
    spent = Decimal(0)
    results = []
    sent = 0
    for row, frozen_body in zip(plan["requests"], bodies, strict=True):
        prefix = f"{sent + 1:03}"
        request = folder / f"{prefix}.request"
        if not request.exists():
            results.append(dict(case=row["case"], verdict="unsent"))
            continue
        sent += 1
        recorded = json.loads(request.read_text(encoding="utf-8"))
        if recorded["body"] != frozen_body or recorded["id"] != row["id"]:
            raise ValueError("request binding")
        response = folder / f"{prefix}.response"
        if not response.exists():
            results.append(dict(case=row["case"], verdict="no_answer", failure="no_response"))
            continue
        raw = json.loads(response.read_text(encoding="utf-8"))["raw"]
        try:
            cost, _, _ = charge(raw)
        except ValueError:
            # Unpriceable usage stops the run, so it can only be the last request sent.
            if sent != seal["requests_attempted"] or seal["failure"] is None:
                raise
            results.append(dict(case=row["case"], verdict="no_answer", failure="usage"))
            continue
        spent += cost
        event_path = folder / f"{prefix}.event"
        event = json.loads(event_path.read_text(encoding="utf-8")) if event_path.exists() else {}
        if event and Decimal(event["cost"]) != cost:
            raise ValueError("charge")
        if event.get("outcome") != "completed":
            failure = event.get("outcome", "no_event")
            results.append(compare(cases[row["case"]], None, failure))
            continue
        answer, failure = parse(output_text(raw))
        result = compare(cases[row["case"]], answer, failure)
        if answer is not None:
            result["model_working"] = answer.working
            result["model_facts"] = answer.facts.model_dump(mode="json")
        results.append(result)
    if sent != seal["requests_attempted"] or spent != Decimal(seal["accounted_usd"]):
        raise ValueError("seal totals")
    summary = dict(
        verdicts=dict(sorted(Counter(r["verdict"] for r in results).items())),
        accounted_usd=str(spent),
        requests=sent,
        needs_owner=[r["case"] for r in results if r["verdict"] not in ("agree",)],
    )
    (folder / "review.md").write_text(render(results, summary, cases), encoding="utf-8")
    return dict(summary=summary, results=results)


def render(results: list[dict], summary: dict, cases: dict[str, Case]) -> str:
    lines = [
        "# Gold check review",
        "",
        f"Model `{MODEL}`, one blinded answer per case. Accounted ${summary['accounted_usd']}.",
        "Each case below needs an owner decision: keep the gold, change it, or fix the manual.",
        "",
        "| Verdict | Count | Meaning |",
        "|---|---|---|",
    ]
    for verdict, count in summary["verdicts"].items():
        lines.append(f"| {verdict} | {count} | {VERDICTS.get(verdict, '')} |")
    for r in results:
        if r["verdict"] == "agree":
            continue
        case = cases[r["case"]]
        lines += [
            "",
            f"## {case.id} · {case.bucket} · {r['verdict']}",
            "",
            f"**Employee note.** {case.employee_note}",
            "",
            "**Receipt.**",
            "",
            "```text",
            case.receipt_text.rstrip(),
            "```",
            "",
            f"**Metadata.** `{canonical(case.metadata.model_dump(mode='json'))}`",
            "",
            f"**Gold decision.** `{canonical(case.expected.model_dump(mode='json'))}`",
            "",
            f"**Hand derivation.** {case.derivation}",
            "",
            f"**Model decision.** `{canonical(r.get('model_decision'))}`",
            "",
            f"**Fact fields that differ.** {', '.join(r.get('facts_diff') or []) or 'none'}",
            "",
            f"**Engine on the model's facts.** `{canonical(r.get('engine_on_model_facts'))}`",
            "",
            f"**Gold facts.** `{canonical(case.gold_facts.model_dump(mode='json'))}`",
            "",
            f"**Model facts.** `{canonical(r.get('model_facts'))}`",
            "",
            "**Model working.**",
            "",
            "```text",
            (r.get("model_working") or r.get("failure") or "").rstrip(),
            "```",
        ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("freeze")
    sub.add_parser("plan")
    check = sub.add_parser("review")
    check.add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.command == "freeze":
        plan = write()
        print(plan["request_ceiling"], plan["worst_case_reserve_usd"], digest(plan))
    elif args.command == "plan":
        plan, _ = build()
        print(plan["request_ceiling"], plan["worst_case_reserve_usd"], digest(plan))
    else:
        print(json.dumps(review(args.folder)["summary"], indent=2))
