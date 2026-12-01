"""Deterministic implementation of policy.md. Decimal only, no I/O, no randomness.

Arm C runs this on the model's extracted facts. Gold decisions are hand-derived from
policy.md and checked against it, so a disagreement between the two fails the test suite.
"""

from dataclasses import dataclass, field
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from .schema import AuditOutput, ClaimFacts, ClaimMetadata

CENT = Decimal("0.01")
ZERO = Decimal("0.00")

# Every constant below appears verbatim in policy.md; tests enforce it.
FX = {
    "USD": Decimal("1"),
    "EUR": Decimal("1.08"),
    "GBP": Decimal("1.27"),
    "CAD": Decimal("0.73"),
    "JPY": Decimal("0.0067"),
}
LATE_DAYS = 60
RECEIPT_THRESHOLD = Decimal("75.00")
ALCOHOL_PER_ATTENDEE = Decimal("40.00")
TIP_RATE = Decimal("0.20")
MEAL_CAPS = {
    ("solo", "standard"): Decimal("50.00"),
    ("solo", "high_cost"): Decimal("75.00"),
    ("team", "standard"): Decimal("65.00"),
    ("team", "high_cost"): Decimal("90.00"),
    ("client", "standard"): Decimal("100.00"),
    ("client", "high_cost"): Decimal("135.00"),
}
ROOM_CAPS = {"standard": Decimal("225.00"), "high_cost": Decimal("350.00")}
FLIGHT_HOURS_PREMIUM = Decimal("6.0")
STIPEND = Decimal("500.00")
PREAPPROVAL_THRESHOLD = Decimal("250.00")
PREAPPROVAL_CATEGORIES = ("equipment", "software", "home_office")
REJECT_RULES = {"R02", "R07", "R08", "R12"}
DEDUCTION_RULES = ("R03", "R04", "R05", "R06", "R08", "R12")


class IncompleteFacts(ValueError):
    """Facts are schema-valid but lack a field this category needs."""


def rnd(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class Result:
    output: AuditOutput
    claimed: Decimal
    gates: frozenset[str]
    deductions: dict[str, Decimal] = field(default_factory=dict)


def meal_kind(facts: ClaimFacts) -> str:
    if facts.external_attendee_count:
        return "client"
    return "solo" if facts.attendee_count == 1 else "team"


def evaluate(facts: ClaimFacts, meta: ClaimMetadata) -> Result:
    meal = facts.category == "meal"
    if meal and (
        facts.attendee_count is None
        or facts.external_attendee_count is None
        or facts.external_attendee_count >= facts.attendee_count
    ):
        raise IncompleteFacts("meal attendees")
    if facts.category == "airfare" and (facts.cabin_class is None or facts.flight_hours is None):
        raise IncompleteFacts("airfare cabin or hours")

    # R09: convert each component separately, before any other rule.
    rate = FX[facts.currency]
    items = [(item, rnd(Decimal(item.amount) * rate)) for item in facts.line_items]
    tax = rnd(Decimal(facts.tax) * rate)
    tip = rnd(Decimal(facts.tip) * rate)
    all_items = sum((usd for _, usd in items), ZERO)
    claimed = all_items + tax + tip
    gates: set[str] = set()
    cut = dict.fromkeys(DEDUCTION_RULES, ZERO)

    # Step 1 (R12).
    cut["R12"] = sum((usd for item, usd in items if item.personal), ZERO)
    if items and all(item.personal for item, _ in items):
        gates.add("R12")

    # Step 2 (R03).
    if meal:
        alcohol = sum(
            (usd for item, usd in items if item.kind == "alcohol" and not item.personal), ZERO
        )
        allowance = (
            ALCOHOL_PER_ATTENDEE * facts.attendee_count if facts.external_attendee_count else ZERO
        )
        cut["R03"] = max(ZERO, alcohol - allowance)

    # Steps 3 and 4.
    eligible = all_items - cut["R12"] - cut["R03"]
    eligible_tax = tax if eligible == all_items else rnd(tax * eligible / all_items)

    # Step 5 (R04).
    if meal:
        cut["R04"] = max(ZERO, tip - rnd(TIP_RATE * eligible))
    allowed_tip = tip - cut["R04"]

    # Step 7 (R06) is computed before step 6 because only lodging uses it.
    if facts.category == "lodging":
        cap = ROOM_CAPS[meta.destination_tier]
        cut["R06"] = sum(
            (
                max(ZERO, usd - cap)
                for item, usd in items
                if item.kind == "room" and not item.personal
            ),
            ZERO,
        )
    subtotal = eligible - cut["R06"] + eligible_tax + allowed_tip

    # Step 6 (R05).
    if meal:
        meal_cap = MEAL_CAPS[(meal_kind(facts), meta.destination_tier)] * facts.attendee_count
        overage = subtotal - meal_cap
        if overage > meal_cap / 2:
            gates.add("R05")
        elif overage > ZERO:
            cut["R05"] = overage

    # Step 8 (R08).
    if facts.category == "home_office":
        remaining = max(ZERO, STIPEND - Decimal(meta.ytd_home_office_used_usd))
        if remaining == ZERO:
            gates.add("R08")
        cut["R08"] = max(ZERO, subtotal - cut["R05"] - remaining)

    approved = subtotal - cut["R05"] - cut["R08"]

    # Remaining reject and escalate rules.
    days = (date.fromisoformat(meta.submission_date) - date.fromisoformat(facts.expense_date)).days
    if days > LATE_DAYS:
        gates.add("R01")
    if claimed > RECEIPT_THRESHOLD and facts.receipt_type != "itemized":
        gates.add("R02")
    if facts.category == "airfare":
        allowed = facts.cabin_class == "economy" or (
            facts.cabin_class == "premium_economy"
            and Decimal(facts.flight_hours) >= FLIGHT_HOURS_PREMIUM
        )
        allowed = allowed or (
            facts.cabin_class == "business"
            and meta.employee_level == "VP"
            and meta.preapproval_status == "approved"
        )
        if not allowed:
            gates.add("R07")
    if facts.category in PREAPPROVAL_CATEGORIES:
        prior = Decimal(meta.prior_same_day_same_vendor_usd)
        if (
            prior > ZERO
            and prior <= PREAPPROVAL_THRESHOLD
            and claimed <= PREAPPROVAL_THRESHOLD
            and prior + claimed > PREAPPROVAL_THRESHOLD
        ):
            gates.add("R10")
        if claimed > PREAPPROVAL_THRESHOLD and meta.preapproval_status != "approved":
            gates.add("R11")

    if gates & REJECT_RULES:
        decision, amount, rules = "reject", ZERO, gates
    elif gates:
        decision, amount, rules = "escalate", ZERO, gates
    elif approved < claimed:
        decision, amount = "approve_partial", approved
        rules = {rule for rule, value in cut.items() if value > ZERO}
    else:
        decision, amount, rules = "approve_full", approved, set()
    output = AuditOutput(
        decision=decision, approved_usd=f"{amount:.2f}", triggered_rules=sorted(rules)
    )
    return Result(output=output, claimed=claimed, gates=frozenset(gates), deductions=cut)
