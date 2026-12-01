"""Typed contracts for claims, extracted facts and audit decisions.

Amounts stay strings on the wire so no value passes through binary floating point.
"""

from datetime import date
from decimal import Decimal
from typing import Annotated, Literal, get_args

from pydantic import BaseModel, ConfigDict, StringConstraints, field_validator

Decision = Literal["approve_full", "approve_partial", "reject", "escalate"]
Category = Literal[
    "meal",
    "lodging",
    "airfare",
    "ground_transport",
    "equipment",
    "software",
    "home_office",
    "other",
]
Currency = Literal["USD", "EUR", "GBP", "CAD", "JPY"]
ReceiptType = Literal["itemized", "summary_only", "missing"]
Kind = Literal["food", "alcohol", "room", "room_tax", "fare", "goods", "other"]
Cabin = Literal["economy", "premium_economy", "business"]
Level = Literal["IC", "Manager", "VP"]
Tier = Literal["standard", "high_cost"]
Preapproval = Literal["approved", "pending", "expired", "none"]
RuleId = Literal["R01", "R02", "R03", "R04", "R05", "R06", "R07", "R08", "R10", "R11", "R12"]

# Printed amounts: whole units (yen) or up to two decimals.
Amount = Annotated[str, StringConstraints(pattern=r"^\d{1,9}(\.\d{1,2})?$")]
# Decisions: dollars with exactly two decimals.
Usd = Annotated[str, StringConstraints(pattern=r"^\d{1,9}\.\d{2}$")]
IsoDate = Annotated[str, StringConstraints(pattern=r"^\d{4}-\d{2}-\d{2}$")]


def _real_date(value: str | None) -> str | None:
    if value is not None:
        date.fromisoformat(value)
    return value


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)


class LineItem(Strict):
    description: str
    kind: Kind
    amount: Amount
    personal: bool


class ClaimFacts(Strict):
    category: Category
    currency: Currency
    expense_date: IsoDate
    receipt_type: ReceiptType
    line_items: list[LineItem]
    tax: Amount
    tip: Amount
    attendee_count: int | None
    external_attendee_count: int | None
    cabin_class: Cabin | None
    flight_hours: Amount | None

    _date = field_validator("expense_date")(_real_date)

    @field_validator("attendee_count")
    @classmethod
    def _positive(cls, value):
        if value is not None and value < 1:
            raise ValueError("attendee count below one")
        return value

    @field_validator("external_attendee_count")
    @classmethod
    def _non_negative(cls, value):
        if value is not None and value < 0:
            raise ValueError("negative count")
        return value


class ClaimMetadata(Strict):
    employee_level: Level
    destination_tier: Tier
    submission_date: IsoDate
    preapproval_status: Preapproval
    ytd_home_office_used_usd: Usd
    prior_same_day_same_vendor_usd: Usd

    _date = field_validator("submission_date")(_real_date)


class AuditOutput(Strict):
    decision: Decision
    approved_usd: Usd
    triggered_rules: list[RuleId]

    @field_validator("triggered_rules")
    @classmethod
    def _unique(cls, value):
        if len(set(value)) != len(value):
            raise ValueError("duplicate rule")
        return value

    def key(self) -> tuple[str, Decimal, frozenset[str]]:
        return self.decision, Decimal(self.approved_usd), frozenset(self.triggered_rules)


def _nullable(schema: dict) -> dict:
    out = dict(schema)
    out["type"] = [schema["type"], "null"]
    if "enum" in schema:
        out["enum"] = [*schema["enum"], None]
    return out


def _enum(alias) -> dict:
    return {"type": "string", "enum": list(get_args(alias))}


AMOUNT_TEXT = {"type": "string", "description": "Amount as printed, for example 12.50"}

# Provider-side structured-output schemas. Strict mode needs every field listed as required.
AUDIT_SCHEMA = {
    "type": "object",
    "properties": {
        "decision": _enum(Decision),
        "approved_usd": {"type": "string", "description": "Dollars with two decimals"},
        "triggered_rules": {"type": "array", "items": _enum(RuleId)},
    },
    "required": ["decision", "approved_usd", "triggered_rules"],
    "additionalProperties": False,
}

FACTS_SCHEMA = {
    "type": "object",
    "properties": {
        "category": _enum(Category),
        "currency": _enum(Currency),
        "expense_date": {"type": "string", "description": "YYYY-MM-DD"},
        "receipt_type": _enum(ReceiptType),
        "line_items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "description": {"type": "string"},
                    "kind": _enum(Kind),
                    "amount": AMOUNT_TEXT,
                    "personal": {"type": "boolean"},
                },
                "required": ["description", "kind", "amount", "personal"],
                "additionalProperties": False,
            },
        },
        "tax": AMOUNT_TEXT,
        "tip": AMOUNT_TEXT,
        "attendee_count": _nullable({"type": "integer"}),
        "external_attendee_count": _nullable({"type": "integer"}),
        "cabin_class": _nullable(_enum(Cabin)),
        "flight_hours": _nullable({"type": "string", "description": "Decimal hours"}),
    },
    "required": [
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
    ],
    "additionalProperties": False,
}
