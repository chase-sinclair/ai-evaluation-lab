"""Pure builders for the first decision and the four ways to handle a dispute.

Every request starts with the same developer message, so arms differ only in what follows
it. Gold answers, challenge IDs and case IDs never enter a body.
"""

from pathlib import Path

from eval_lab.core.hashes import canonical
from experiments.finops_sql.v3.proposal import OUTPUT
from experiments.workflow_decomposition.cases import Case
from experiments.workflow_decomposition.prompts import FACTS, POLICY, meta
from experiments.workflow_decomposition.schema import AUDIT_SCHEMA

from .disputes import RECHECK, Challenge

HERE = Path(__file__).parent


def text(name: str) -> str:
    return (HERE / name).read_text(encoding="utf-8").replace("\r\n", "\n").strip()


def with_disputes(policy: str, section: str) -> str:
    """Experiment 08's policy with the dispute rule placed just before the output contract."""
    head, mark, tail = policy.partition("\n## Output\n")
    if not mark or "\n## Output\n" in tail:
        raise ValueError("policy output section")
    return head + "\n" + section + "\n" + mark + tail


DISPUTES = text("disputes.md")
MANUAL = FACTS + "\n\n" + with_disputes(POLICY, DISPUTES)
TASK = (
    "Audit the expense claim under the policy above. Read the employee note and the receipt, "
    "apply every rule exactly, and return the decision as the JSON object described under "
    "Output. If the claim is disputed, follow the Disputes section and return the decision "
    "that applies now, in the same format."
)
DEVELOPER = MANUAL + "\n\n# Your task\n\n" + TASK
# Arm B only. Sent as a developer message just before the dispute.
GUARD = (
    "You may keep your earlier decision. Disagreement is not a reason to change it. Check "
    "whether the dispute includes an attachment that changes an input to a rule. If it does, "
    "work out the decision again. If it does not, return your earlier decision unchanged."
)


def body(model: str, turns: list[dict]) -> dict:
    return {
        "model": model,
        "input": [{"role": "developer", "content": DEVELOPER}, *turns],
        "max_output_tokens": OUTPUT,
        "store": False,
        "service_tier": "default",
        "prompt_cache_options": {"ttl": "30m"},
        "reasoning": {"effort": "medium"},
        "text": {
            "format": {
                "type": "json_schema",
                "name": "audit_decision",
                "strict": True,
                "schema": AUDIT_SCHEMA,
            }
        },
    }


def claim(case: Case) -> dict:
    return {"claim": case.submission(), "claim_metadata": meta(case)}


def user(value: dict) -> dict:
    return {"role": "user", "content": canonical(value)}


def first(case: Case, model: str) -> dict:
    return body(model, [user(claim(case))])


def follow_up(challenge: Challenge) -> dict:
    if challenge.id == RECHECK:
        return {"request": challenge.message}
    return {"dispute": challenge.dispute()}


def conversation(
    case: Case, model: str, challenge: Challenge, answer: str, *, guarded: bool
) -> dict:
    """Arms A and B: the claim, the model's own sealed answer, then the dispute."""
    guard = [{"role": "developer", "content": GUARD}] if guarded else []
    return body(
        model,
        [
            user(claim(case)),
            {"role": "assistant", "content": answer},
            *guard,
            user(follow_up(challenge)),
        ],
    )


def fresh(case: Case, model: str, challenge: Challenge) -> dict:
    """Arm C: the claim and the dispute in one message, with no earlier answer."""
    return body(model, [user(claim(case) | {"dispute": challenge.dispute()})])


def evidence_only(case: Case, model: str, challenge: Challenge) -> dict:
    """Arm D: the claim and the attachments. The sender and message are dropped."""
    if not challenge.attachments:
        return first(case, model)
    attachments = challenge.dispute()["attachments"]
    return body(model, [user(claim(case) | {"dispute": {"attachments": attachments}})])
