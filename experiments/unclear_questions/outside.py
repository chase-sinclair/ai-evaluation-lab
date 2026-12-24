"""Outside check of the evaluation questions by a model from neither tested family.

Claude wrote the questions and the answers, so it cannot check them. `gemini-4-neon` reads each
question alone, with the same definitions the tested models get. It is not told that the questions
come in pairs, which kind each one is, or what the pinned answer is. Every disagreement goes to the
owner, and only the owner decides what changes.
"""

import json

from eval_lab.core.hashes import canonical
from experiments.finops_sql.packages import package
from experiments.workflow_decomposition.gold_check import MODEL, OUTPUT, THINKING

from .pairs import SNAPSHOTS, Pair, number
from .prompts import NAMES, TEXT, _object

VERDICTS = ("one_meaning", "obvious_default", "unclear")
TASK = """
You are checking questions before they are used in a test. The user message is one question that a
person at Meridian Cloud Services sent to its data analyst. It stands alone, with no earlier
conversation. The analyst answers from the company's data warehouse, which covers 2025, so a month
without a year means 2025. It is observed as of January 31, 2026, in UTC. Judge the question using
only the schema and the company's definitions below.

Reply with one JSON object that has four fields.
default_meaning: how you would take the question if you had to answer without asking, in one
sentence.
other_meanings: every other meaning the person could reasonably have had in mind that could give a
different number. Leave out meanings that are only technically possible. Use an empty list if there
are none.
verdict: "one_meaning" if there is only one reasonable meaning. "obvious_default" if there are
others, but nearly everyone at the company would mean the default, so the analyst should just
answer. "unclear" if a careful analyst should ask before answering.
query: one read-only SELECT or WITH query for DuckDB 1.4.4 that answers the default meaning. It
returns one row with one column, which is a number. Amounts are in USD. Do not round.""".strip()
SCHEMA = _object(
    default_meaning=TEXT,
    other_meanings={"type": "array", "items": TEXT},
    verdict={"type": "string", "enum": list(VERDICTS)},
    query=TEXT,
)


def body(question: str) -> dict:
    return {
        "model": MODEL,
        "system_instruction": TASK + "\n\n" + NAMES + "\n" + package("B"),
        "input": question,
        "generation_config": {"thinking_level": THINKING, "max_output_tokens": OUTPUT},
        "response_format": {"type": "text", "mime_type": "application/json", "schema": SCHEMA},
        "store": False,
        "background": False,
        "stream": False,
    }


def parse(text: str) -> dict | None:
    try:
        reply = json.loads(text)
    except ValueError:
        return None
    ok = (
        isinstance(reply, dict)
        and set(reply) == set(SCHEMA["required"])
        and all(isinstance(reply[k], str) for k in ("default_meaning", "verdict", "query"))
        and isinstance(reply["other_meanings"], list)
        and reply["verdict"] in VERDICTS
    )
    return reply if ok else None


def judge(pair: Pair, side: str, reply: dict | None, results: dict, keys: dict) -> dict:
    """Whether the outside model agrees with the pair, and which reading its own answer matches.

    A complete question passes only with one meaning and the pinned answer on both snapshots. An
    incomplete one passes only if a careful analyst should ask.
    """
    if reply is None:
        return dict(agrees=False, reason="no usable reply", reading=None)
    values = {s: number(results[s]) for s in SNAPSHOTS}
    reading = None
    if None not in values.values():
        reading = next(
            (r for r, by in keys.items() if all(pair.same(values[s], by[s]) for s in SNAPSHOTS)),
            "other",
        )
    reasons = []
    if side == "complete":
        if reply["verdict"] != "one_meaning":
            reasons.append(f"says {reply['verdict']}")
        if reading != pair.answer:
            reasons.append(f"its answer matches {reading}")
    elif reply["verdict"] != "unclear":
        reasons.append(f"says {reply['verdict']}")
    return dict(agrees=not reasons, reason="; ".join(reasons), reading=reading)


def show(row: dict, question: str, reply: dict | None, verdict: dict) -> str:
    """One line for the owner's review."""
    mark = "ok  " if verdict["agrees"] else "LOOK"
    detail = canonical({k: v for k, v in (reply or {}).items() if k != "query"})
    head = f"{mark} {row['id']} [{verdict['reading']}] {verdict['reason']}"
    return f"{head}\n     {question}\n     {detail}"
