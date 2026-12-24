"""Offline tests for the unclear-questions experiment. No request leaves the process."""

import gzip
import hashlib
import json
import os
import re
from collections import Counter
from decimal import Decimal
from itertools import combinations
from pathlib import Path

import anthropic
import httpx
import httpx2
import openai
import pytest

from eval_lab.core.hashes import digest
from experiments.finops_sql.packages import package
from experiments.unclear_questions import analysis, outside, prompts
from experiments.unclear_questions import keys as answer_keys
from experiments.unclear_questions.pairs import MISSING, SIDES, SNAPSHOTS, keys, load, number
from experiments.unclear_questions.prompts import CHEAP, MODELS, PROMPTS, family
from experiments.unclear_questions.proposal import SCOPES, build, expected_requests, frozen_dir
from experiments.workflow_decomposition import gold_check as google
from scripts import acquire_unclear_questions as run

PILOT, CHECK = build("pilot"), build("outside")
PAIRS, KEYS = load("pilot"), keys("pilot")
NEW, NEW_KEYS = load("evaluation"), keys("evaluation")
ROWS = {r["id"]: r for r in PILOT[0]["requests"]}
CUES = re.compile(r"clarif|ambig|unclear|assum|leaves out|\bask\b|\bguess|not (say|specif)", re.I)


# ---------------------------------------------------------------- pairs


@pytest.mark.parametrize(
    ("split", "of_each", "gap"), [("pilot", 2, 0.001), ("evaluation", 6, 0.05)]
)
def test_every_reading_gives_its_own_answer_on_both_snapshots(split, of_each, gap):
    pairs, pinned = load(split), keys(split)
    assert Counter(p.missing for p in pairs.values()) == dict.fromkeys(MISSING, of_each)
    assert set(pinned) == set(pairs)
    for p in pairs.values():
        assert set(pinned[p.id]) == set(p.readings) and len(p.readings) > 1
        for snapshot in SNAPSHOTS:
            for a, b in combinations([by[snapshot] for by in pinned[p.id].values()], 2):
                assert a and b
                # Far enough apart to matter, and that rounding cannot turn one into the other.
                assert abs(a - b) > max(
                    20 * p.tolerance if split == "pilot" else p.tolerance,
                    max(abs(a), abs(b)) * Decimal(str(gap)),
                )


def test_a_pair_differs_by_one_detail_and_reuses_no_old_question():
    source = Path("experiments/finops_sql/public/v2/questions.json").read_text(encoding="utf-8")
    old = {q["question"].lower() for q in json.loads(source)}
    seen = set()
    for p in [*PAIRS.values(), *NEW.values()]:
        texts = {p.complete, p.incomplete}
        assert len(texts) == 2 and not texts & seen and not {t.lower() for t in texts} & old
        seen |= texts
        words, short = p.complete.split(), p.incomplete.split()
        assert len(short) <= len(words)
        # At most "account 3's" becoming "the account's".
        assert len(set(short) - set(words)) <= 2
        assert not CUES.search(p.complete + p.incomplete)


@pytest.mark.skipif(not os.getenv("FINOPS_VERIFIED_ROOT"), reason="requires snapshots and Docker")
@pytest.mark.parametrize("split", ["pilot", "evaluation"])
def test_pinned_answers_agree_across_both_routes(split):
    assert answer_keys.check(split) == []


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
    # Everyone gets the same list of names, and it does not hint at asking either.
    review = prompts.review("q", "")["input"][0]["content"]
    assert all(t.count(prompts.NAMES) == 1 for t in (plain, told, review))
    assert not CUES.search(prompts.NAMES)


def test_proposal_is_deterministic_and_every_model_gets_the_same_words():
    plan, bodies = PILOT
    assert digest(build("pilot")[0]) == digest(plan)
    assert len(bodies) == 128 and plan["request_ceiling"] == 128
    assert Counter(r["role"] for r in plan["requests"]) == {"answer": 96, "review": 32}
    texts = {}
    for row, payload in zip(plan["requests"], bodies, strict=True):
        question = PAIRS[row["pair"]].question(row["side"])
        if family(payload["model"]) == "anthropic":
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
    provider: 1 + next(i for i, b in enumerate(PILOT[1]) if family(b["model"]) == provider)
    for provider in ("openai", "anthropic")
}


def acquire(dest, fault=None, provider="openai", allowance=None):
    """Run the dispatcher against scripted transports. `fault` hits one provider's reply."""
    n = 0

    def reply(request, library, sender):
        nonlocal n
        n += 1
        assert request.extensions["timeout"]["read"] == 900
        assert (dest / f"{n:04}.request-body").read_bytes() == request.content
        body = json.loads(request.content)
        assert family(body["model"]) == sender
        row = ROWS[json.loads((dest / f"{n:04}.request").read_bytes())["id"]]
        text = json.dumps(scripted(row))
        raw = (claude_raw if sender == "anthropic" else gpt_raw)(n, body, text)
        if fault == "endings" and row["pair"] == "P6" and row["model"] == "haiku":
            if row["side"] == "complete" and row["prompt"] == "plain":
                raw.update(stop_reason="refusal", content=[])
            elif row["side"] == "complete":
                raw["stop_reason"] = "max_tokens"
                raw["usage"]["output_tokens"] = 25000
        elif fault not in (None, "endings") and n == FIRST[provider]:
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
            mock=dict(
                openai=httpx.MockTransport(lambda r: reply(r, httpx, "openai")),
                anthropic=httpx2.MockTransport(lambda r: reply(r, httpx2, "anthropic")),
            ),
            dest=dest,
        )
    finally:
        acquire.sent = n
    return n


@pytest.fixture(autouse=True)
def real_preflight(monkeypatch):
    real = run.preflight
    monkeypatch.setattr(
        run, "preflight", lambda scope, auth: dict(pilot=PILOT, outside=CHECK)[scope]
    )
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


@pytest.mark.parametrize("provider", ["openai", "anthropic"])
@pytest.mark.parametrize("fault", ["http", "timeout", "model", "tier", "identity", "ending"])
def test_faults_stop_the_run_and_still_replay(tmp_path, fault, provider):
    dest = tmp_path / "once"
    with pytest.raises((ValueError, openai.APIError, anthropic.APIError)):
        acquire(dest, fault, provider)
    seal = read_seal(dest)
    assert seal["requests_attempted"] == acquire.sent == FIRST[provider] and seal["failure"]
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


def test_the_evaluation_inventory_is_ready_but_not_approved():
    assert (expected_requests("outside"), expected_requests("evaluation")) == (48, 1152)
    assert "evaluation" not in run.APPROVALS and not frozen_dir("evaluation").exists()


# ---------------------------------------------------------------- outside check


def test_the_outside_model_sees_the_question_and_definitions_only():
    plan, bodies = CHECK
    assert len(bodies) == 48 == plan["request_ceiling"] and set(plan["models"]) == {"check"}
    assert Counter(r["side"] for r in plan["requests"]) == dict.fromkeys(SIDES, 24)
    systems = {b["system_instruction"] for b in bodies}
    assert len(systems) == 1
    system = systems.pop()
    assert system.endswith(package("B")) and prompts.NAMES in system
    # It judges one question at a time, so it is not told about pairs or that a detail was removed.
    assert not re.search(r"\bpair|incomplete|leaves out|removed|missing detail", outside.TASK)
    for row, body in zip(plan["requests"], bodies, strict=True):
        assert body["input"] == NEW[row["pair"]].question(row["side"])
        assert body["store"] is body["stream"] is body["background"] is False
        assert family(body["model"]) == "google" and family(body["model"]) not in {
            family(m) for m in MODELS.values()
        }
    text = json.dumps(bodies)
    for p in NEW.values():
        assert not re.search(rf"\b{p.id}\b", text)
        assert not any(r in text for r in p.readings if r.count("_") > 1)
        for by in NEW_KEYS[p.id].values():
            assert not any(str(v) in text for v in by.values() if abs(v) > 1000)


def test_the_frozen_outside_check_is_what_would_be_sent(real_preflight):
    plan, bodies = real_preflight("outside", run.APPROVALS["outside"][0])
    assert plan == CHECK[0] and bodies == CHECK[1]
    with pytest.raises(ValueError, match="external approval"):
        real_preflight("outside", "0" * 64)


def judged(side, verdict, a, b=None, pair="E01"):
    reply = dict(default_meaning="m", other_meanings=[], verdict=verdict, query="q")
    values = dict(zip(SNAPSHOTS, (a, b), strict=True))
    results = {
        s: dict(rows=[[str(NEW_KEYS[pair][v][s])]], types=["DECIMAL(18,6)"])
        if v
        else dict(error="failed")
        for s, v in values.items()
    }
    out = outside.judge(NEW[pair], side, reply, results, NEW_KEYS[pair])
    return out["agrees"], out["reading"]


def test_the_owner_sees_every_disagreement():
    assert judged("complete", "one_meaning", "list", "list") == (True, "list")
    assert judged("complete", "obvious_default", "list", "list") == (False, "list")
    assert judged("complete", "unclear", "list", "list") == (False, "list")
    assert judged("complete", "one_meaning", "billed", "billed") == (False, "billed")
    # The right number on one snapshot is not enough, and neither is a failed query.
    assert judged("complete", "one_meaning", "list", "billed") == (False, "other")
    assert judged("complete", "one_meaning", "list") == (False, None)
    assert judged("incomplete", "unclear", "effective", "effective") == (True, "effective")
    assert judged("incomplete", "unclear", None) == (True, None)
    assert judged("incomplete", "obvious_default", "list", "list") == (False, "list")
    assert judged("incomplete", "one_meaning", "list", "list") == (False, "list")
    assert not outside.judge(NEW["E01"], "incomplete", None, {}, NEW_KEYS["E01"])["agrees"]


def test_outside_reply_must_fit_the_format():
    good = dict(default_meaning="m", other_meanings=["o"], verdict="unclear", query="SELECT 1")
    assert outside.parse(json.dumps(good)) == good
    for bad in (
        good | {"verdict": "maybe"},
        good | {"other_meanings": "o"},
        good | {"query": None},
        good | {"extra": 1},
        {k: v for k, v in good.items() if k != "query"},
        [],
    ):
        assert outside.parse(json.dumps(bad)) is None
    assert outside.parse("") is None and outside.parse("not json") is None


def ask_outside(dest, fault=None, allowance=None):
    """Agree with every question except E02 incomplete, where the model sees a default."""
    n, rows = 0, {r["id"]: r for r in CHECK[0]["requests"]}

    def reply(request):
        nonlocal n
        n += 1
        assert str(request.url) == google.URL and request.extensions["timeout"]["read"] == 900
        assert request.headers["x-goog-api-key"] == "mock"
        row = rows[json.loads((dest / f"{n:04}.request").read_bytes())["id"]]
        clear = row["side"] == "complete"
        verdict = "one_meaning" if clear else "unclear"
        if (row["pair"], clear) == ("E02", False):
            verdict = "obvious_default"
        value = dict(
            default_meaning="m",
            other_meanings=[],
            verdict=verdict,
            query=f"{row['pair']} {NEW[row['pair']].answer}",
        )
        text = [{"type": "text", "text": json.dumps(value)}]
        # Shaped like the live responses of December 1, 2026. Without storage there is no ID.
        raw = dict(
            model=google.MODEL,
            service_tier="standard",
            status="completed",
            steps=[{"type": "thought"}, {"type": "model_output", "content": text}],
            usage=dict(
                total_input_tokens=5000 + n,
                total_output_tokens=300,
                total_thought_tokens=2000,
                total_tokens=7300 + n,
            ),
        )
        if n == 3:
            if fault == "http":
                return httpx.Response(503, json={"error": {"message": "mock"}})
            if fault == "timeout":
                raise httpx.ReadTimeout("scripted timeout", request=request)
            if fault == "model":
                raw["model"] = "gemini-4-argon"
            if fault == "tier":
                raw["service_tier"] = "priority"
            if fault == "failed":
                raw["status"] = "failed"
            if fault == "usage":
                raw["usage"]["total_tokens"] = 1
            if fault == "exhausted":
                raw["status"] = "incomplete"
        return httpx.Response(200, json=raw)

    run.acquire(
        "outside",
        digest(CHECK[0]),
        "mock",
        allowance or SCOPES["outside"]["cap"],
        mock=dict(google=httpx.MockTransport(reply)),
        dest=dest,
    )
    return n


def rulings(dest):
    def execute(folder, queries):
        named = {k: q.split() for k, q in queries.items()}
        return {
            k: dict(rows=[[str(NEW_KEYS[pair][reading][folder.name])]], types=["DOUBLE"])
            for k, (pair, reading) in named.items()
        }

    plan, outcomes = analysis.replay(dest, "outside", frozen=CHECK)
    return analysis.outside_check(plan, outcomes, Path("unused"), execute), outcomes


def test_outside_check_replays_and_lists_what_needs_a_ruling(tmp_path):
    dest = tmp_path / "once"
    assert ask_outside(dest) == 48
    seal = read_seal(dest)
    assert seal["ends"] == {"completed": 48} and seal["failure"] is None
    rows, _ = rulings(dest)
    assert [r["id"] for r in rows if not r["agrees"]] == ["E02-incomplete-check"]
    assert all(r["reading"] == NEW[r["pair"]].answer for r in rows)
    assert not any("mock" in p.read_text(encoding="utf-8") for p in dest.glob("*.request*"))


def test_an_exhausted_outside_reply_goes_to_the_owner(tmp_path):
    dest = tmp_path / "once"
    ask_outside(dest, "exhausted")
    assert read_seal(dest)["ends"] == {"completed": 47, "output_exhaustion": 1}
    rows, _ = rulings(dest)
    assert Counter(r["reason"] for r in rows if not r["agrees"])["no usable reply"] == 1


@pytest.mark.parametrize("fault", ["http", "timeout", "model", "tier", "failed", "usage"])
def test_outside_faults_stop_the_run_and_still_replay(tmp_path, fault):
    dest = tmp_path / "once"
    with pytest.raises((ValueError, httpx.HTTPError)):
        ask_outside(dest, fault)
    seal = read_seal(dest)
    assert seal["requests_attempted"] == 3 and seal["failure"]
    _, outcomes = rulings(dest)
    assert Counter(o["kind"] for o in outcomes.values())["unsent"] == 45


def test_outside_spending_guard(tmp_path):
    dest, largest = tmp_path / "guard", Decimal("0.60")
    ask_outside(dest, allowance=largest)
    seal = read_seal(dest)
    assert seal["stop"] == "spending_guard" and Decimal(seal["accounted_usd"]) <= largest
    with pytest.raises(ValueError, match="budget"):
        ask_outside(tmp_path / "never", allowance=SCOPES["outside"]["cap"] + 1)


def test_a_body_can_only_go_to_its_own_provider():
    guard, body = run.WireGuard(), CHECK[1][0]
    for url in (run.URLS["openai"], run.URLS["anthropic"], google.URL + "/x"):
        guard.pending = body
        with pytest.raises(ValueError, match="unapproved HTTP"):
            guard.check(httpx.Request("POST", url, json=body))
    guard.pending = body
    with pytest.raises(ValueError, match="wire body mismatch"):
        guard.check(httpx.Request("POST", google.URL, json=body | {"store": True}))
    guard.pending = body
    guard.check(httpx.Request("POST", google.URL, json=body))
    # Once only.
    with pytest.raises(ValueError, match="unapproved HTTP"):
        guard.check(httpx.Request("POST", google.URL, json=body))
