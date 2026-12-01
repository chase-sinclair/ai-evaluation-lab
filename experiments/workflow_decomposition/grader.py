"""Deterministic parsing and grading. No model judges anything here."""

from collections import Counter
from dataclasses import dataclass
from decimal import Decimal

from pydantic import ValidationError

from eval_lab.providers.openai_adapter import parse_arguments

from .policy_engine import IncompleteFacts, evaluate
from .schema import AuditOutput, ClaimFacts, ClaimMetadata

FACT_FIELDS = (
    "category",
    "currency",
    "expense_date",
    "receipt_type",
    "line_items",
    "tax",
    "tip",
    "attendee_count",
    "external_attendee_count",
    "cabin_class",
    "flight_hours",
)


@dataclass(frozen=True)
class Parsed:
    value: AuditOutput | ClaimFacts | None
    failure: str | None = None


def _parse(text: str | None, model):
    if not text:
        return Parsed(None, "no_output")
    try:
        obj = parse_arguments(text)
    except (ValueError, TypeError):
        return Parsed(None, "malformed_json")
    try:
        return Parsed(model.model_validate(obj))
    except ValidationError:
        return Parsed(None, "schema_error")


def parse_audit(text: str | None) -> Parsed:
    return _parse(text, AuditOutput)


def parse_facts(text: str | None) -> Parsed:
    return _parse(text, ClaimFacts)


def hybrid(facts: ClaimFacts, metadata: ClaimMetadata) -> Parsed:
    """Arm C: the policy engine on extracted facts."""
    try:
        return Parsed(evaluate(facts, metadata).output)
    except (IncompleteFacts, ArithmeticError, KeyError, ValueError):
        return Parsed(None, "incomplete_facts")


def payout(out: AuditOutput | None) -> Decimal:
    if out is None or out.decision in ("reject", "escalate"):
        return Decimal(0)
    return Decimal(out.approved_usd)


def grade(parsed: Parsed, expected: AuditOutput) -> dict:
    out = parsed.value
    if out is None:
        return dict(
            failure=parsed.failure,
            decision=False,
            financial=False,
            strict=False,
            paid=Decimal(0),
            error=None,
        )
    decision = out.decision == expected.decision
    financial = decision and Decimal(out.approved_usd) == Decimal(expected.approved_usd)
    strict = financial and set(out.triggered_rules) == set(expected.triggered_rules)
    if strict:
        error = None
    elif not decision:
        error = "wrong_decision"
    elif not financial:
        error = "wrong_amount"
    else:
        error = "wrong_rules"
    return dict(
        failure=None,
        decision=decision,
        financial=financial,
        strict=strict,
        paid=payout(out),
        error=error,
    )


def exposure(predicted: AuditOutput | None, expected: AuditOutput) -> dict[str, Decimal]:
    """Overpayment and shortfall against the gold payout, in dollars."""
    paid, owed = payout(predicted), payout(expected)
    held = predicted is None or predicted.decision in ("reject", "escalate")
    return {
        "overpaid": max(Decimal(0), paid - owed),
        "underpaid": Decimal(0) if held else max(Decimal(0), owed - paid),
        "withheld": owed if held else Decimal(0),
    }


def item_bag(facts: ClaimFacts) -> Counter:
    return Counter((i.kind, Decimal(i.amount), i.personal) for i in facts.line_items)


def field_value(facts: ClaimFacts, name: str):
    value = getattr(facts, name)
    if name == "line_items":
        return item_bag(facts)
    if name in ("tax", "tip", "flight_hours") and value is not None:
        return Decimal(value)
    return value


def extraction_diff(extracted: ClaimFacts, gold: ClaimFacts) -> list[str]:
    """Fields that differ. Line items compare as a multiset of kind, amount and personal."""
    return [n for n in FACT_FIELDS if field_value(extracted, n) != field_value(gold, n)]
