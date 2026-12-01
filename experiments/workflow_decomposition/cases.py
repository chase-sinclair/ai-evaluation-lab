"""Load and validate the authored development and evaluation cases."""

from collections import Counter
from decimal import Decimal
from functools import cache
from pathlib import Path

import yaml

from .policy_engine import evaluate
from .schema import AuditOutput, ClaimFacts, ClaimMetadata, Strict

HERE = Path(__file__).parent
FILES = {"development": HERE / "dev_cases.yaml", "evaluation": HERE / "eval_cases.yaml"}
IDS = {
    "development": [f"D{n:02}" for n in range(1, 11)],
    "evaluation": [f"E{n:02}" for n in range(1, 37)],
}
BUCKETS = {
    "clean_approval": 6,
    "single_deduction": 6,
    "compounding": 8,
    "rejection": 6,
    "escalation": 6,
    "precedence": 4,
}


class Case(Strict):
    id: str
    bucket: str | None = None
    employee_note: str
    receipt_text: str
    metadata: ClaimMetadata
    receipt_total: str
    gold_facts: ClaimFacts
    expected: AuditOutput
    derivation: str

    def submission(self) -> dict:
        """What every arm that reads the raw claim sees. Never gold facts or expectations."""
        return {"employee_note": self.employee_note, "receipt_text": self.receipt_text}


@cache
def load(split: str) -> tuple[Case, ...]:
    raw = yaml.safe_load(FILES[split].read_text(encoding="utf-8"))
    cases = tuple(Case.model_validate(row) for row in raw)
    if [c.id for c in cases] != IDS[split]:
        raise ValueError(f"{split} case inventory")
    for case in cases:
        facts = case.gold_facts
        printed = sum((Decimal(i.amount) for i in facts.line_items), Decimal(0))
        if printed + Decimal(facts.tax) + Decimal(facts.tip) != Decimal(case.receipt_total):
            raise ValueError(f"{case.id} gold facts do not sum to the receipt total")
        if split == "evaluation" and case.bucket not in BUCKETS:
            raise ValueError(f"{case.id} bucket")
        if split == "development" and case.bucket is not None:
            raise ValueError(f"{case.id} development cases have no bucket")
    if split == "evaluation" and Counter(c.bucket for c in cases) != BUCKETS:
        raise ValueError("bucket balance")
    return cases


def oracle_mismatches(split: str) -> dict[str, tuple[AuditOutput, AuditOutput]]:
    """Cases whose hand-derived expectation differs from the engine on the gold facts."""
    return {
        c.id: (c.expected, out)
        for c in load(split)
        if (out := evaluate(c.gold_facts, c.metadata).output).key() != c.expected.key()
    }
