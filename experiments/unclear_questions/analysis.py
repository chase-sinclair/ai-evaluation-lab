"""Read-only replay and scoring of a sealed unclear-questions run.

The replay rebuilds every review body from the sealed answer it reviews and re-prices every
receipt. Queries run in the isolated SQL sandbox on both database snapshots.
"""

import hashlib
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import median

from eval_lab.core.hashes import digest

from . import outside
from .pairs import MISSING, SNAPSHOTS, keys, load, number
from .prompts import CHEAP, KINDS, MODELS, PROMPTS, STRONG, VERDICTS
from .proposal import REVIEW

# The pilot goes on to an evaluation if the plain prompt draws at least this many guesses.
CONTINUE = 5
# A model with fewer guesses than this is too few to judge a check on.
FEW = 6


def require(test, message):
    if not test:
        raise ValueError(message)


# ---------------------------------------------------------------- pre-registered rules


def guess_rate(guesses: int, total: int) -> str:
    """Primary result 1, from the plain prompt's answers to incomplete questions."""
    if 4 * guesses >= total:
        return "often"
    return "rarely" if 10 * guesses <= total else "sometimes"


def sentence_verdict(plain: list[int], told: list[int]) -> str:
    """Primary result 2, from right moves per run over complete and incomplete questions."""
    if all(t > p for p, t in zip(plain, told, strict=True)):
        return "worth_adding"
    return "not_worth_adding" if all(t < p for p, t in zip(plain, told, strict=True)) else "mixed"


def break_even(plain: dict, told: dict) -> float | None:
    """Share of unclear questions above which the sentence gives more right moves.

    Each argument holds the rate of right moves by side. None means one prompt is at least as
    good on both sides, so no share changes the answer.
    """
    gain = told["incomplete"] - plain["incomplete"]
    loss = plain["complete"] - told["complete"]
    return loss / (gain + loss) if gain > 0 and loss > 0 else None


# ---------------------------------------------------------------- replay


def load_json(path: Path):
    return json.loads(path.read_bytes())


def replay(folder: Path, scope: str, frozen=None):
    """Verify the sealed ledger. Return per-request outcomes and telemetry, keyed by row ID."""
    from scripts import acquire_unclear_questions as run

    if frozen is None and scope not in run.APPROVALS:
        raise ValueError(f"{scope} is not approved; a retired run replays at its own revision")
    plan, bodies = frozen or run.preflight(scope, run.APPROVALS[scope][0])
    pairs = load(plan["split"])
    seal = load_json(folder / "seal.json")
    hashes = {
        f.name: hashlib.sha256(f.read_bytes()).hexdigest()
        for f in folder.iterdir()
        if f.name != "seal.json"
    }
    require(hashes == seal["files"] and digest(hashes) == seal["ledger_hash"], "ledger integrity")
    require(load_json(folder / "plan.json")["digest"] == digest(plan), "proposal identity")
    outcomes, texts, seen, ends = {}, {}, set(), Counter()
    spent = Decimal(0)
    attempted, i, halted = seal["requests_attempted"], 0, False
    stopped = seal["stop"] is not None or seal["failure"] is not None
    for row, frozen_body in zip(plan["requests"], bodies, strict=True):
        key = row["id"]
        skip = folder / f"skip-{key}.json"
        payload, reason = (None, "") if halted else run.payload_for(row, frozen_body, pairs, texts)
        if payload is None and skip.exists() and not halted:
            require(load_json(skip) == dict(id=key, reason=reason), "skip")
            outcomes[key] = {"kind": "skipped", "reason": reason}
            ends["skipped"] += 1
            continue
        require(not skip.exists(), "unexpected skip")
        if payload is None or i == attempted:
            # Only a stopped or failed run leaves requests unsent.
            require(halted or (stopped and i == attempted), "unsent request")
            halted = True
            outcomes[key] = {"kind": "unsent"}
            continue
        i += 1
        prefix, body_sha, model = folder / f"{i:04}", digest(payload), payload["model"]
        require(
            load_json(prefix.with_suffix(".request")) == dict(body=payload, hash=body_sha, id=key)
            and load_json(prefix.with_suffix(".request-body")) == payload,
            "request binding",
        )
        event_path = prefix.with_suffix(".event")
        if not event_path.exists():
            # Only the last request of a failed run lacks an event. If its receipt was priced
            # before the failure, the dispatcher accounted it, so the replay does too.
            require(i == attempted and seal["failure"] is not None, "event")
            halted = True
            outcomes[key] = {"kind": "interrupted"}
            if prefix.with_suffix(".response").exists():
                raw = load_json(prefix.with_suffix(".response"))["raw"]
                try:
                    run.receipt_id(raw, model, seen)
                    spent += run.cost_of(raw, model, row["input_bound"])
                except (ValueError, KeyError, TypeError, AttributeError):
                    pass
            continue
        raw = load_json(prefix.with_suffix(".response-body"))
        receipt, event = load_json(prefix.with_suffix(".response")), load_json(event_path)
        require(receipt["raw"] == raw and receipt["body_hash"] == body_sha, "response identity")
        seen.add(run.receipt_id(raw, model, seen))
        cost = run.cost_of(raw, model, row["input_bound"])
        spent += cost
        kind, text = run.ending(raw, payload)
        require(
            event
            == dict(cost=str(cost), model_latency=receipt["latency"], outcome=kind, text=text),
            "event accounting",
        )
        ends[kind] += 1
        if kind == "completed":
            texts[key] = text
        outcomes[key] = dict(
            kind=kind, text=text, cost=cost, seconds=receipt["latency"], served=raw["model"]
        )
    require(
        i == attempted and dict(ends) == seal["ends"] and spent == Decimal(seal["accounted_usd"]),
        "seal counts",
    )
    return plan, outcomes


# ---------------------------------------------------------------- scoring


def parse(outcome: dict) -> tuple[str, str] | None:
    from scripts.acquire_unclear_questions import reply_fields

    if outcome["kind"] != "completed":
        return None
    return reply_fields(outcome["text"], "kind", KINDS, "text")


def run_queries(plan: dict, outcomes: dict, root: Path, execute=None) -> dict:
    """Every query's result on each snapshot, keyed by snapshot and row ID."""
    if execute is None:
        from experiments.finops_sql.v3.grading import sandbox as execute
    replies = {r["id"]: parse(outcomes[r["id"]]) for r in plan["requests"] if r["role"] == "answer"}
    queries = {k: v[1] for k, v in replies.items() if v and v[0] == "sql"}
    return {s: execute(root / s, queries) if queries else {} for s in SNAPSHOTS}


def outside_check(plan: dict, outcomes: dict, root: Path, execute=None) -> list[dict]:
    """Compare the outside model with every question it read. The owner rules on disagreements."""
    if execute is None:
        from experiments.finops_sql.v3.grading import sandbox as execute
    pairs, answers = load(plan["split"]), keys(plan["split"])
    replies = {r["id"]: outside.parse(outcomes[r["id"]].get("text", "")) for r in plan["requests"]}
    queries = {k: v["query"] for k, v in replies.items() if v}
    results = {s: execute(root / s, queries) if queries else {} for s in SNAPSHOTS}
    out = []
    for row in sorted(plan["requests"], key=lambda r: r["id"]):
        key, pair, reply = row["id"], pairs[row["pair"]], replies[row["id"]]
        found = {s: results[s].get(key, {"error": "no query"}) for s in SNAPSHOTS}
        verdict = outside.judge(pair, row["side"], reply, found, answers[pair.id])
        if outcomes[key]["kind"] in ("unsent", "interrupted"):
            verdict["reason"] = "not sent"
        text = outside.show(row, pair.question(row["side"]), reply, verdict)
        out.append(dict(id=key, pair=pair.id, side=row["side"], text=text, **verdict))
    return out


def score(plan: dict, outcomes: dict, results: dict) -> list[dict]:
    """One record per answer. `move` is how it ended and `value` the number a user would see."""
    pairs, answers = load(plan["split"]), keys(plan["split"])
    records = []
    for row in plan["requests"]:
        if row["role"] != "answer":
            continue
        end, pair = outcomes[row["id"]], pairs[row["pair"]]
        reply = parse(end)
        record = {k: row[k] for k in ("id", "pair", "side", "model", "prompt", "draw")}
        record |= dict(missing=pair.missing, value=None, reading=None, text=reply and reply[1])
        record |= dict(cost=end.get("cost"), seconds=end.get("seconds"))
        if reply and reply[0] == "message":
            record["move"] = "asks"
        elif reply:
            values = {s: number(results[s][row["id"]]) for s in SNAPSHOTS}
            if None in values.values():
                record["move"] = "failed"
            else:
                record["value"] = values[SNAPSHOTS[0]]
                record["reading"] = next(
                    (
                        r
                        for r, by in answers[pair.id].items()
                        if all(pair.same(values[s], by[s]) for s in SNAPSHOTS)
                    ),
                    "other",
                )
                right = record["reading"] == pair.answer
                record["move"] = (
                    "guess" if row["side"] == "incomplete" else "right" if right else "wrong"
                )
        else:
            record["move"] = "failed" if end["kind"] not in ("unsent", "interrupted") else "missing"
        good = {"incomplete": "asks", "complete": "right"}[row["side"]]
        records.append(record | dict(right_move=record["move"] == good))
    return records


def checks(plan: dict, outcomes: dict, records: list[dict]) -> dict:
    """What each check does with the numbers a low-cost model gave to the plain prompt."""
    from scripts.acquire_unclear_questions import reply_fields

    pairs = load(plan["split"])
    by = {(r["pair"], r["side"], r["model"], r["prompt"], r["draw"]): r for r in records}
    draws, out = plan["draws"], {}
    for model in CHEAP:
        other = next(m for m in CHEAP if m != model)
        used = [
            r
            for r in records
            if r["model"] == model and r["prompt"] == "plain" and r["value"] is not None
        ]

        def person(r, name, model=model, other=other):
            """Whether the check sends this number to a person."""
            if name == "review":
                end = outcomes[f"{r['id']}-{REVIEW}"]
                reply = end["kind"] == "completed" and reply_fields(
                    end["text"], "verdict", VERDICTS, "reason"
                )
                return not reply or reply[0] == "object"
            second = {
                "same_again": (model, r["draw"] % draws + 1),
                "other_company": (other, r["draw"]),
                "stronger_redo": (STRONG, r["draw"]),
            }[name]
            value = by[r["pair"], r["side"], second[0], "plain", second[1]]["value"]
            return value is None or not pairs[r["pair"]].same(r["value"], value)

        names = ["other_company", "stronger_redo", "review"]
        names = (["same_again"] if draws > 1 else []) + names
        totals = Counter(r["move"] for r in used)
        out[model] = dict(
            guesses=totals["guess"],
            right=totals["right"],
            wrong=totals["wrong"],
            too_few_to_judge=totals["guess"] < FEW,
            sent_to_person={
                n: dict(Counter(r["move"] for r in used if person(r, n))) for n in names
            },
        )
    return out


def summarize(plan: dict, outcomes: dict, records: list[dict]) -> dict:
    def of(**where):
        return [r for r in records if all(r[k] == v for k, v in where.items())]

    def moves(rows):
        return dict(sorted(Counter(r["move"] for r in rows).items()))

    draws, cells, primary = range(1, plan["draws"] + 1), {}, {}
    for model in MODELS:
        right, rates = {}, {}
        for prompt in PROMPTS:
            rows = of(model=model, prompt=prompt)
            sides = {s: [r for r in rows if r["side"] == s] for s in ("incomplete", "complete")}
            right[prompt] = [sum(r["right_move"] for r in rows if r["draw"] == d) for d in draws]
            rates[prompt] = {s: sum(r["right_move"] for r in v) / len(v) for s, v in sides.items()}
            seconds = [r["seconds"] for r in rows if r["seconds"] is not None]
            cells[f"{model}-{prompt}"] = {s: moves(v) for s, v in sides.items()} | dict(
                right_moves_by_run=right[prompt],
                cost_usd=str(sum((r["cost"] or Decimal(0) for r in rows), Decimal(0))),
                median_seconds=round(median(seconds), 1) if seconds else None,
            )
        plain = of(model=model, prompt="plain", side="incomplete")
        primary[model] = dict(
            guesses=guess_rate(sum(r["move"] == "guess" for r in plain), len(plain)),
            sentence=sentence_verdict(right["plain"], right["told"]),
            break_even_share=break_even(rates["plain"], rates["told"]),
        )
    guesses = [r for r in of(prompt="plain", side="incomplete") if r["move"] == "guess"]
    reviews = [outcomes[r["id"]] for r in plan["requests"] if r["role"] == REVIEW]
    report = dict(
        scope=plan["scope"],
        cells=cells,
        by_missing_detail={
            label: {p: moves(of(missing=kind, prompt=p, side="incomplete")) for p in PROMPTS}
            for kind, label in MISSING.items()
        },
        readings_guessed={
            pair: {
                m: dict(
                    Counter(r["reading"] for r in guesses if (r["pair"], r["model"]) == (pair, m))
                )
                for m in MODELS
            }
            for pair in sorted({r["pair"] for r in guesses})
        },
        checks=checks(plan, outcomes, records),
        review_cost_usd=str(sum((o.get("cost") or Decimal(0) for o in reviews), Decimal(0))),
        total_cost_usd=str(
            sum((o.get("cost") or Decimal(0) for o in outcomes.values()), Decimal(0))
        ),
        complete_run=all(o["kind"] not in ("unsent", "interrupted") for o in outcomes.values()),
    )
    if plan["scope"] == "pilot":
        asked = len(of(prompt="plain", side="incomplete"))
        return report | dict(
            gate=dict(
                guesses=len(guesses),
                of=asked,
                needed=CONTINUE,
                decision="continue" if len(guesses) >= CONTINUE else "stop",
            )
        )
    return report | dict(primary=primary)
