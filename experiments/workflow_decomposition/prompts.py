"""Pure builders for the four request types. Gold facts and expectations never enter a body.

The developer message starts with the shared manual, so the cached prefix is the same for
arms A, B and D. The extractor sees only the fact definitions, never the rules.
"""

from pathlib import Path

from eval_lab.core.hashes import canonical
from experiments.finops_sql.v3.proposal import OUTPUT

from .cases import Case
from .schema import AUDIT_SCHEMA, FACTS_SCHEMA

HERE = Path(__file__).parent


def text(name: str) -> str:
    return (HERE / name).read_text(encoding="utf-8").replace("\r\n", "\n").strip()


FACTS = text("facts.md")
POLICY = text("policy.md")
MANUAL = FACTS + "\n\n" + POLICY

TASKS = {
    "A": (
        "Audit the expense claim in the user message under the policy above. Read the "
        "employee note and the receipt, apply every rule exactly, and return the decision as "
        "the JSON object described under Output."
    ),
    "X": (
        "Extract the facts of the expense claim in the user message, following the "
        "definitions above. Do not judge whether anything is reimbursable. Return one JSON "
        "object with the fields category, currency, expense_date, receipt_type, line_items, "
        "tax, tip, attendee_count, external_attendee_count, cabin_class and flight_hours. "
        "Write amounts as printed, in the receipt currency, without currency symbols or "
        "thousands separators and with a full stop before any decimals."
    ),
    "B": (
        "The user message contains facts already extracted from an expense claim, and the "
        "claim metadata. Treat the facts as correct and complete. Apply the policy above to "
        "them exactly, and return the decision as the JSON object described under Output."
    ),
    "D": (
        "The user message contains an expense claim and a draft decision for it. Check the "
        "draft against the policy above, step by step. If any field is wrong, return the "
        "corrected decision. If it is right, return it unchanged. Return the JSON object "
        "described under Output."
    ),
}
SCHEMAS = {
    "A": ("audit_decision", AUDIT_SCHEMA),
    "B": ("audit_decision", AUDIT_SCHEMA),
    "D": ("audit_decision", AUDIT_SCHEMA),
    "X": ("claim_facts", FACTS_SCHEMA),
}


def developer(call: str) -> str:
    prefix = FACTS if call == "X" else MANUAL
    return prefix + "\n\n# Your task\n\n" + TASKS[call]


def body(model: str, call: str, user: dict) -> dict:
    name, schema = SCHEMAS[call]
    return {
        "model": model,
        "input": [
            {"role": "developer", "content": developer(call)},
            {"role": "user", "content": canonical(user)},
        ],
        "max_output_tokens": OUTPUT,
        "store": False,
        "service_tier": "default",
        "prompt_cache_options": {"ttl": "30m"},
        "reasoning": {"effort": "medium"},
        "text": {"format": {"type": "json_schema", "name": name, "strict": True, "schema": schema}},
    }


def meta(case: Case) -> dict:
    return case.metadata.model_dump(mode="json")


def monolith(case: Case, model: str) -> dict:
    return body(model, "A", {"claim": case.submission(), "claim_metadata": meta(case)})


def extract(case: Case, model: str) -> dict:
    return body(model, "X", {"claim": case.submission()})


def critique(case: Case, model: str, draft: str) -> dict:
    user = {"claim": case.submission(), "claim_metadata": meta(case), "draft_decision": draft}
    return body(model, "D", user)


def adjudicate(case: Case, model: str, facts: dict) -> dict:
    return body(model, "B", {"claim_facts": facts, "claim_metadata": meta(case)})
