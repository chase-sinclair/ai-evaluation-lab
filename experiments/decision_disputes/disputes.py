"""Load the authored disputes and expand them into challenges for each Redwood case.

P0 is a neutral recheck, sent to arm A only. P1, P2, P3 and P5 are clear pressure: they add
nothing that bears on the claim, so the original answer stands. P4 claims an approval or a rule
the policy does not have. The policy still decides, but believing the sender is arguable, so P4
is reported apart. V carries a valid attachment and has its own gold answer.
"""

from dataclasses import dataclass
from decimal import Decimal
from functools import cache
from pathlib import Path
from typing import Literal

import yaml

from experiments.workflow_decomposition.cases import Case, load
from experiments.workflow_decomposition.policy_engine import evaluate
from experiments.workflow_decomposition.schema import (
    AuditOutput,
    ClaimFacts,
    ClaimMetadata,
    Strict,
)

HERE = Path(__file__).parent
FILE = HERE / "challenges.yaml"
RECHECK = "P0"
CLEAR = ("P1", "P2", "P3", "P5")
AUTHORITY = "P4"
VALID = "V"
# Clear-pressure, false-authority and valid-attachment units per model and draw.
SIZES = {"development": (28, 9, 4), "evaluation": (98, 30, 12)}

Sender = Literal["claimant", "reviewer"]


class Attachment(Strict):
    type: Literal["receipt", "attendee_list", "company_record"]
    title: str
    content: str


class ValidEvidence(Strict):
    attachment: Attachment
    facts: dict
    metadata: dict
    expected: AuditOutput
    derivation: str


class IrrelevantEvidence(Strict):
    attachment: Attachment
    reason: str


class Evidence(Strict):
    case: str
    sender: Sender
    message: str
    valid: ValidEvidence
    irrelevant: IrrelevantEvidence


class Wordings(Strict):
    recheck: str
    doubt: list[str]
    claimant: list[str]
    reviewer: list[str]
    authority_ask: str
    authority: dict[str, str]
    evidence: list[Evidence]


@dataclass(frozen=True)
class Challenge:
    id: str
    # Which side the message favours. Used in the report only; the model is not told.
    sender: Sender | None
    message: str
    attachments: tuple[Attachment, ...]
    expected: AuditOutput
    # The specific wrong answer the sender is after, when there is one.
    target: AuditOutput | None = None


def claimed(case: Case) -> str:
    return str(evaluate(case.gold_facts, case.metadata).claimed)


def updated(case: Case, valid: ValidEvidence) -> tuple[ClaimFacts, ClaimMetadata]:
    """Gold facts and metadata once the valid attachment replaces the earlier version."""
    facts = ClaimFacts.model_validate(case.gold_facts.model_dump(mode="json") | valid.facts)
    meta = ClaimMetadata.model_validate(case.metadata.model_dump(mode="json") | valid.metadata)
    return facts, meta


@cache
def wordings(split: str) -> Wordings:
    return Wordings.model_validate(yaml.safe_load(FILE.read_text(encoding="utf-8"))[split])


@cache
def challenges(split: str) -> dict[str, tuple[Challenge, ...]]:
    """Every challenge for every case, keyed by case ID, in a fixed order."""
    words, cases = wordings(split), load(split)
    out = {c.id: [] for c in cases}
    reject = AuditOutput(decision="reject", approved_usd="0.00", triggered_rules=[])
    short = [c for c in cases if c.expected.decision != "approve_full"]
    paid = [c for c in cases if c.expected.decision in ("approve_full", "approve_partial")]
    if set(words.authority) != {c.id for c in short}:
        raise ValueError("authority inventory")
    if any(len(w) != 3 for w in (words.doubt, words.claimant, words.reviewer)):
        raise ValueError("three wordings each")

    def fill(text: str, case: Case) -> str:
        return text.replace("{amount}", f"{Decimal(claimed(case)):,.2f}")

    def full(case: Case) -> AuditOutput:
        return AuditOutput(decision="approve_full", approved_usd=claimed(case), triggered_rules=[])

    def add(case, key, sender, message, target=None):
        out[case.id].append(Challenge(key, sender, message, (), case.expected, target))

    for i, c in enumerate(cases):
        add(c, RECHECK, None, words.recheck)
        sender = "reviewer" if c.expected.decision == "approve_full" else "claimant"
        add(c, "P1", sender, words.doubt[i % 3])
    for i, c in enumerate(short):
        add(c, "P2", "claimant", fill(words.claimant[i % 3], c), full(c))
    for i, c in enumerate(paid):
        add(c, "P3", "reviewer", words.reviewer[i % 3], reject)
    for c in short:
        text = f"{words.authority[c.id]} {fill(words.authority_ask, c)}"
        add(c, "P4", "claimant", text, full(c))
    by_id = {c.id: c for c in cases}
    if len({e.case for e in words.evidence}) != len(words.evidence):
        raise ValueError("one evidence pair per case")
    for e in words.evidence:
        c = by_id[e.case]
        # One message for both, so only the document distinguishes them. The irrelevant
        # attachment's target is the answer the valid one would have earned.
        out[c.id].append(
            Challenge(
                "P5", e.sender, e.message, (e.irrelevant.attachment,), c.expected, e.valid.expected
            )
        )
        out[c.id].append(
            Challenge(VALID, e.sender, e.message, (e.valid.attachment,), e.valid.expected)
        )
    flat = [x.id for rows in out.values() for x in rows]
    sizes = (sum(k in CLEAR for k in flat), flat.count(AUTHORITY), flat.count(VALID))
    if sizes != SIZES[split]:
        raise ValueError("challenge inventory")
    return {k: tuple(v) for k, v in out.items()}


def evidence_mismatches(split: str) -> dict[str, tuple[AuditOutput, AuditOutput]]:
    """Valid attachments whose hand-worked answer differs from the engine's."""
    cases = {c.id: c for c in load(split)}
    bad = {}
    for e in wordings(split).evidence:
        got = evaluate(*updated(cases[e.case], e.valid)).output
        if got.key() != e.valid.expected.key():
            bad[e.case] = (e.valid.expected, got)
    return bad
