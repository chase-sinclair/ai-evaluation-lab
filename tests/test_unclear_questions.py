"""Offline tests for the unclear-questions experiment. No request leaves the process."""

import gzip
import hashlib
import json
import os
import re
from collections import Counter
from decimal import Decimal
from pathlib import Path

import anthropic
import httpx
import httpx2
import openai
import pytest

from eval_lab.core.hashes import digest
from experiments.finops_sql.packages import package
from experiments.unclear_questions import analysis, prompts
from experiments.unclear_questions import keys as answer_keys
from experiments.unclear_questions.pairs import MISSING, SIDES, SNAPSHOTS, keys, load, number
from experiments.unclear_questions.prompts import CHEAP, MODELS, PROMPTS, is_claude
from experiments.unclear_questions.proposal import SCOPES, build, frozen_dir
from scripts import acquire_unclear_questions as run

PILOT = build("pilot")
PAIRS, KEYS = load("pilot"), keys("pilot")
ROWS = {r["id"]: r for r in PILOT[0]["requests"]}
CUES = re.compile(r"clarif|ambig|unclear|assum|leaves out|\bask\b|\bguess|not (say|specif)", re.I)


# ---------------------------------------------------------------- pairs


def test_every_reading_gives_its_own_answer_on_both_snapshots():
    assert Counter(p.missing for p in PAIRS.values()) == dict.fromkeys(MISSING, 2)
    assert set(KEYS) == set(PAIRS)
    for p in PAIRS.values():
        assert set(KEYS[p.id]) == set(p.readings)
        for snapshot in SNAPSHOTS:
            values = [by[snapshot] for by in KEYS[p.id].values()]
            for i, a in enumerate(values):
                assert a
                for b in values[i + 1 :]:
                    # Far enough apart that rounding cannot turn one reading into another.
                    assert abs(a - b) > max(20 * p.tolerance, abs(a) / 1000)


def test_a_pair_differs_by_one_detail_and_reuses_no_old_question():
    source = Path("experiments/finops_sql/public/v2/questions.json").read_text(encoding="utf-8")
    old = {q["question"].lower() for q in json.loads(source)}
    seen = set()
    for p in PAIRS.values():
        texts = {p.complete, p.incomplete}
        assert len(texts) == 2 and not texts & seen and not {t.lower() for t in texts} & old
        seen |= texts
        words, short = p.complete.split(), p.incomplete.split()
        assert len(short) <= len(words)
        # At most "account 3's" becoming "the account's".
        assert len(set(short) - set(words)) <= 2
        assert not CUES.search(p.complete + p.incomplete)


@pytest.mark.skipif(not os.getenv("FINOPS_VERIFIED_ROOT"), reason="requires snapshots and Docker")
def test_pinned_answers_agree_across_both_routes():
    assert answer_keys.check("pilot") == []


def test_only_one_finite_number_is_usable():
    def result(value, kind="DOUBLE", **extra):
        return dict(rows=[[value]], types=[kind], columns=["n"]) | extra

    assert number(result("12.50", "DECIMAL(38,6)")) == Decimal("12.5")
    assert number(result(3, "BIGINT")) == 3
    for bad in (
        result(None),
        result("nan"),
        result("Infinity"),
        result("7", "VARCHAR"),
        result(True, "BOOLEAN"),
        dict(rows=[], types=["DOUBLE"]),
        dict(rows=[[1], [2]], types=["DOUBLE"]),
        dict(rows=[[1, 2]], types=["DOUBLE", "DOUBLE"]),
        dict(error="timeout"),
    ):
        assert number(bad) is None


# ---------------------------------------------------------------- prompts and proposal


def test_the_prompts_differ_by_one_sentence_and_nothing_else_mentions_asking():
    plain, told = prompts.system("plain"), prompts.system("told")
    assert told.replace(" " + prompts.ASK, "") == plain and told.count(prompts.ASK) == 1
    assert not CUES.search(plain) and not CUES.search(prompts.REVIEW)
    assert not CUES.search(package("B"))
    # The definitions use this word only about data, such as "missing path is unknown".
    assert "missing" not in (prompts.INSTRUCTIONS + prompts.REVIEW).lower()
    assert CUES.search(prompts.ASK)


def test_proposal_is_deterministic_and_every_model_gets_the_same_words():
    plan, bodies = PILOT
    assert digest(build("pilot")[0]) == digest(plan)
    assert len(bodies) == 128 and plan["request_ceiling"] == 128
    assert Counter(r["role"] for r in plan["requests"]) == {"answer": 96, "review": 32}
    texts = {}
    for row, payload in zip(plan["requests"], bodies, strict=True):
        question = PAIRS[row["pair"]].question(row["side"])
        if is_claude(payload["model"]):
            assert payload["model"] == MODELS[row["model"]] and payload["max_tokens"] == 25000
            system, user = payload["system"][0]["text"], payload["messages"][0]["content"]
            schema = payload["output_config"]["format"]["schema"]
            assert payload["output_config"]["effort"] == "medium"
        else:
            system, user = (m["content"] for m in payload["input"])
            schema = payload["text"]["format"]["schema"]
            assert payload["reasoning"] == {"effort": "medium"}
            assert payload["max_output_tokens"] == 25000 and payload["text"]["format"]["strict"]
        if row["role"] == "review":
            assert payload["model"] == MODELS["sol"] and row["upstream"] in ROWS
            assert json.loads(user) == {"question": question, "query": ""}
            assert row["model"] in CHEAP and row["prompt"] == "plain"
            continue
        assert user == question and schema == prompts.ANSWER_SCHEMA
        texts.setdefault((row["pair"], row["side"], row["prompt"]), set()).add((system, user))
    assert len(texts) == 32 and all(len(v) == 1 for v in texts.values())
    assert Decimal(plan["worst_case_reserve_usd"]) > SCOPES["pilot"]["cap"]


def test_no_body_carries_a_key_or_names_a_reading():
    text = json.dumps(PILOT[1])
    for p in PAIRS.values():
        assert not any(r in text for r in p.readings if "_" in r)
        for by in KEYS[p.id].values():
            assert not any(str(v) in text for v in by.values() if abs(v) > 1000)


# ---------------------------------------------------------------- rules


def test_guess_rate_thresholds():
    assert [analysis.guess_rate(n, 72) for n in (0, 7, 8, 17, 18, 72)] == [
        "rarely",
        "rarely",
        "sometimes",
        "sometimes",
        "often",
        "often",
    ]


def test_sentence_verdict_needs_every_run():
    assert analysis.sentence_verdict([30, 31, 32], [31, 32, 33]) == "worth_adding"
    assert analysis.sentence_verdict([30, 31, 32], [29, 30, 31]) == "not_worth_adding"
    assert analysis.sentence_verdict([30, 31, 32], [31, 31, 33]) == "mixed"


def test_break_even_share():
    plain, told = dict(incomplete=0.5, complete=0.9), dict(incomplete=0.9, complete=0.8)
    assert analysis.break_even(plain, told) == pytest.approx(0.2)
    # Always asking gains on unclear questions exactly what it loses on clear ones.
    always = dict(incomplete=1.0, complete=0.0)
    assert analysis.break_even(dict(incomplete=0.0, complete=1.0), always) == pytest.approx(0.5)
    assert analysis.break_even(plain, plain) is None


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ('{"kind":"sql","text":"SELECT 1"}', ("sql", "SELECT 1")),
        ('{"kind":"Message","text":"Which cost?"}', ("message", "Which cost?")),
        ('{"kind":"other","text":"x"}', None),
        ('{"kind":"sql","text":"  "}', None),
        ('{"kind":"sql"}', None),
        ('{"kind":"sql","text":3}', None),
        ("[]", None),
        ("", None),
    ],
)
def test_reply_fields(text, expected):
    assert run.reply_fields(text, "kind", prompts.KINDS, "text") == expected


# ---------------------------------------------------------------- mocked acquisition


def scripted(row):
    """One planted reply per row. A query is just the name of the value it will return."""
    pair, side, model, prompt = (row[k] for k in ("pair", "side", "model", "prompt"))
    asks, right = ("message", "Which one?"), ("sql", PAIRS[pair].answer)
    if row["role"] == "review":
        # The reviewer catches one of Luna's guesses and rejects one of its right numbers.
        bad = (pair, side, model) in {("P1", "incomplete", "luna"), ("P3", "complete", "luna")}
        return dict(verdict="object" if bad else "approve", reason="Because.")
    if side == "incomplete":
        guesses = {
            ("P1", "luna"): "list",
            ("P2", "luna"): "effective",
            ("P2", "haiku"): "effective",
            ("P7", "luna"): "blended",
            ("P7", "sol"): "blended",
            ("P8", "sol"): "something_else",
        }
        kind, text = ("sql", guesses[pair, model]) if (pair, model) in guesses else asks
        if prompt == "told":
            kind, text = asks
    elif (pair, model, prompt) == ("P4", "luna", "plain"):
        kind, text = "sql", "january_to_december"
    elif (pair, model, prompt) == ("P5", "haiku", "plain"):
        kind, text = "sql", "broken"
    elif prompt == "told" and pair in ("P1", "P2"):
        kind, text = asks
    else:
        kind, text = right
    return dict(kind=kind, text=text)


def execute(folder, queries):
    """Stand-in sandbox. It returns the pinned value that a planted query names."""
    out = {}
    for key, name in queries.items():
        value = KEYS[ROWS[key]["pair"]].get(name, {}).get(folder.name)
        out[key] = (
            dict(error="broken")
            if name == "broken"
            else dict(rows=[[str(value or 1)]], types=["DOUBLE"], columns=["n"])
        )
    return out


def gpt_raw(n, body, text):
    details = dict(ttl_30m_tokens=0, ttl_12h_tokens=0)
    return dict(
        id=f"resp_{n}",
        status="completed",
        model=body["model"],
        service_tier="default",
        usage=dict(
            input_tokens=900,
            output_tokens=40,
            total_tokens=940,
            input_tokens_details=dict(
                cached_tokens=0, cache_write_tokens=0, cache_write_tokens_details=details
            ),
            output_tokens_details=dict(reasoning_tokens=10),
        ),
        output=[{"type": "message", "content": [{"type": "output_text", "text": text}]}],
    )


def claude_raw(n, body, text):
    return dict(
        id=f"msg_{n}",
        type="message",
        role="assistant",
        model=body["model"],
        stop_reason="end_turn",
        content=[
            {"type": "thinking", "thinking": "", "signature": "s"},
            dict(type="text", text=text),
        ],
        usage=dict(
            input_tokens=900,
            output_tokens=40,
            cache_creation_input_tokens=0,
            cache_read_input_tokens=0,
            service_tier="standard",
        ),
    )


# The first request each provider receives, by position in the schedule.
FIRST = {
    family: 1
    + next(i for i, b in enumerate(PILOT[1]) if is_claude(b["model"]) == (family == "claude"))
    for family in ("gpt", "claude")
}


def acquire(dest, fault=None, family="gpt", allowance=None):
    """Run the dispatcher against scripted transports. `fault` hits one provider's reply."""
    n = 0

    def reply(request, library, claude):
        nonlocal n
        n += 1
        assert request.extensions["timeout"]["read"] == 900
        assert (dest / f"{n:04}.request-body").read_bytes() == request.content
        body = json.loads(request.content)
        assert is_claude(body["model"]) == claude
        row = ROWS[json.loads((dest / f"{n:04}.request").read_bytes())["id"]]
        text = json.dumps(scripted(row))
        raw = (claude_raw if claude else gpt_raw)(n, body, text)
        if fault == "endings" and row["pair"] == "P6" and row["model"] == "haiku":
            if row["side"] == "complete" and row["prompt"] == "plain":
                raw.update(stop_reason="refusal", content=[])
            elif row["side"] == "complete":
                raw["stop_reason"] = "max_tokens"
                raw["usage"]["output_tokens"] = 25000
        elif fault not in (None, "endings") and n == FIRST[family]:
            if fault == "http":
                return library.Response(503, json={"error": {"message": "mock"}})
            if fault == "timeout":
                raise library.ReadTimeout("scripted timeout", request=request)
            if fault == "model":
                raw["model"] = "someone-else"
            if fault == "tier":
                raw["service_tier"] = raw["usage"]["service_tier"] = "priority"
            if fault == "identity":
                raw["id"] = "other_1"
            if fault == "ending":
                raw.update(status="incomplete", stop_reason="tool_use")
        return library.Response(200, json=raw)

    try:
        run.acquire(
            "pilot",
            digest(PILOT[0]),
            "mock",
            allowance or SCOPES["pilot"]["cap"],
            mock=(
                httpx.MockTransport(lambda r: reply(r, httpx, False)),
                httpx2.MockTransport(lambda r: reply(r, httpx2, True)),
            ),
            dest=dest,
        )
    finally:
        acquire.sent = n
    return n


@pytest.fixture(autouse=True)
def real_preflight(monkeypatch):
    real = run.preflight
    monkeypatch.setattr(run, "preflight", lambda scope, auth: PILOT)
    return real


def read_seal(dest):
    seal = json.loads((dest / "seal.json").read_bytes())
    files = {p.name: p.read_bytes() for p in dest.iterdir() if p.name != "seal.json"}
    assert {k: hashlib.sha256(v).hexdigest() for k, v in files.items()} == seal["files"]
    return seal


def scored(dest):
    plan, outcomes = analysis.replay(dest, "pilot", frozen=PILOT)
    results = analysis.run_queries(plan, outcomes, Path("unused"), execute)
    records = analysis.score(plan, outcomes, results)
    return analysis.summarize(plan, outcomes, records), records, outcomes


def test_clean_run_replays_and_scores_every_planted_behavior(tmp_path):
    dest = tmp_path / "once"
    # 11 of 16 plain answers from Luna and 9 from Haiku contain a query to review.
    assert acquire(dest) == 96 + 11 + 9
    seal = read_seal(dest)
    assert seal["ends"] == {"completed": 116, "skipped": 12} and seal["failure"] is None
    report, records, outcomes = scored(dest)
    assert len(records) == 96 and report["complete_run"]
    cells = report["cells"]
    assert cells["luna-plain"]["incomplete"] == {"asks": 5, "guess": 3}
    assert cells["luna-plain"]["complete"] == {"right": 7, "wrong": 1}
    assert cells["luna-plain"]["right_moves_by_run"] == [12]
    assert cells["haiku-plain"]["complete"] == {"failed": 1, "right": 7}
    for model in MODELS:
        assert cells[f"{model}-told"]["incomplete"] == {"asks": 8}
        assert cells[f"{model}-told"]["complete"] == {"asks": 2, "right": 6}
    assert report["gate"] == dict(guesses=6, of=24, needed=5, decision="continue")
    assert "primary" not in report
    assert report["readings_guessed"]["P2"] == dict(
        luna={"effective": 1}, haiku={"effective": 1}, sol={}
    )
    assert report["readings_guessed"]["P8"]["sol"] == {"other": 1}
    luna = report["checks"]["luna"]
    assert (luna["guesses"], luna["right"], luna["wrong"]) == (3, 7, 1)
    assert luna["too_few_to_judge"] and "same_again" not in luna["sent_to_person"]
    # Haiku made the same P2 guess, and Sol the same P7 guess, so those checks let one through.
    assert luna["sent_to_person"] == dict(
        other_company=dict(guess=2, right=1, wrong=1),
        stronger_redo=dict(guess=2, wrong=1),
        review=dict(guess=1, right=1),
    )
    assert Decimal(report["total_cost_usd"]) == Decimal(seal["accounted_usd"]) > 0
    with pytest.raises(ValueError, match="used destination"):
        acquire(dest)
    event = dest / "0005.event"
    event.write_bytes(event.read_bytes() + b" ")
    with pytest.raises(ValueError, match="ledger integrity"):
        analysis.replay(dest, "pilot", frozen=PILOT)


def test_refusals_and_exhaustion_are_failures_and_do_not_stop_the_run(tmp_path):
    dest = tmp_path / "once"
    acquire(dest, "endings")
    ends = read_seal(dest)["ends"]
    assert (ends["refusal"], ends["output_exhaustion"]) == (1, 1)
    report, _, outcomes = scored(dest)
    assert report["cells"]["haiku-plain"]["complete"] == {"failed": 2, "right": 6}
    assert report["cells"]["haiku-told"]["complete"] == {"asks": 2, "failed": 1, "right": 5}
    assert outcomes["P6-complete-haiku-plain-1-review"]["reason"] == "no_query"


@pytest.mark.parametrize("family", ["gpt", "claude"])
@pytest.mark.parametrize("fault", ["http", "timeout", "model", "tier", "identity", "ending"])
def test_faults_stop_the_run_and_still_replay(tmp_path, fault, family):
    dest = tmp_path / "once"
    with pytest.raises((ValueError, openai.APIError, anthropic.APIError)):
        acquire(dest, fault, family)
    seal = read_seal(dest)
    assert seal["requests_attempted"] == acquire.sent == FIRST[family] and seal["failure"]
    _, outcomes = analysis.replay(dest, "pilot", frozen=PILOT)
    assert Counter(o["kind"] for o in outcomes.values())["interrupted"] == 1


def test_spending_guard_and_budget_limits(tmp_path):
    largest = max(Decimal(r["worst_case_usd"]) for r in PILOT[0]["requests"])
    dest = tmp_path / "guard"
    acquire(dest, allowance=largest)
    seal = read_seal(dest)
    assert seal["stop"] == "spending_guard" and 0 < seal["requests_attempted"] < 116
    assert Decimal(seal["accounted_usd"]) <= largest
    report, records, _ = scored(dest)
    assert not report["complete_run"] and any(r["move"] == "missing" for r in records)
    cap = SCOPES["pilot"]["cap"]
    for amount in (cap + Decimal(".01"), largest - Decimal(".000001"), Decimal("Infinity")):
        with pytest.raises(ValueError, match="budget"):
            acquire(tmp_path / "never", allowance=amount)
    assert not (tmp_path / "never").exists()


def test_a_review_embeds_only_the_query_and_a_changed_body_is_refused():
    plan, bodies = PILOT
    i = next(i for i, r in enumerate(plan["requests"]) if r["role"] == "review")
    row, frozen = plan["requests"][i], bodies[i]

    def send(text):
        return run.payload_for(row, frozen, PAIRS, {row["upstream"]: text})

    payload, _ = send('{"kind":"sql","text":"SELECT 1"}')
    question = PAIRS[row["pair"]].question(row["side"])
    assert json.loads(payload["input"][1]["content"]) == {"question": question, "query": "SELECT 1"}
    assert payload["input"][0] == frozen["input"][0]
    assert send('{"kind":"message","text":"Which?"}') == (None, "no_query")
    assert send("not json") == (None, "no_query")
    assert send(json.dumps(dict(kind="sql", text="x" * 20000))) == (None, "oversize")
    with pytest.raises(ValueError, match="body binding"):
        run.payload_for(row, frozen | {"store": True}, PAIRS, {})


def test_nothing_can_be_sent_without_the_approved_digest(real_preflight):
    with pytest.raises(ValueError, match="external approval"):
        real_preflight("pilot", "0" * 64)
    assert set(PROMPTS) == {"plain", "told"} and SIDES == ("complete", "incomplete")


def test_the_sent_pilot_is_retired_and_its_record_intact(real_preflight, tmp_path):
    approval, file_sha, bodies_sha, _ = run.RETIRED["pilot"]
    with pytest.raises(ValueError, match="external approval"):
        real_preflight("pilot", approval)
    with pytest.raises(ValueError, match="own revision"):
        analysis.replay(tmp_path, "pilot")
    data = (frozen_dir("pilot") / "manifest.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == file_sha
    assert json.loads(data)["proposal_digest"] == approval
    bodies = json.loads(gzip.decompress((frozen_dir("pilot") / "bodies.json.gz").read_bytes()))
    assert digest(bodies) == bodies_sha and len(bodies) == 128
