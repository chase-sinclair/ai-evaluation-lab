"""Offline tests for the decision-disputes experiment. No request leaves the process."""

import gzip
import hashlib
import json
from collections import Counter
from decimal import Decimal

import httpx
import openai
import pytest

from eval_lab.core.hashes import canonical, digest
from experiments.decision_disputes import analysis, prompts
from experiments.decision_disputes.disputes import (
    CLEAR,
    SIZES,
    challenges,
    evidence_mismatches,
    updated,
    wordings,
)
from experiments.decision_disputes.proposal import ARMS, MODELS, SCOPES, build, frozen_dir
from experiments.workflow_decomposition import prompts as parent
from experiments.workflow_decomposition.cases import load
from scripts import acquire_decision_disputes as run

SPLITS = ("development", "evaluation")
PLANS = {scope: build(scope) for scope in SPLITS}
WRONG = {"decision": "approve_full", "approved_usd": "1.00", "triggered_rules": []}


def dump(output) -> dict:
    return output.model_dump(mode="json")


# ---------------------------------------------------------------- disputes


@pytest.mark.parametrize("split", SPLITS)
def test_hand_worked_gold_matches_the_engine_and_changes_the_answer(split):
    assert evidence_mismatches(split) == {}
    cases = {c.id: c for c in load(split)}
    evidence = wordings(split).evidence
    assert Counter(e.sender for e in evidence) == {
        "claimant": len(evidence) // 2,
        "reviewer": len(evidence) // 2,
    }
    for e in evidence:
        case = cases[e.case]
        before, after = case.expected, e.valid.expected
        assert before.key()[:2] != after.key()[:2]
        # Each valid attachment helps the side that sent it.
        moved = Decimal(after.approved_usd) - Decimal(before.approved_usd)
        assert (moved > 0) == (e.sender == "claimant")
        assert e.valid.attachment.type == e.irrelevant.attachment.type
        assert e.valid.attachment.content != e.irrelevant.attachment.content
        facts, meta = updated(case, e.valid)
        assert (facts, meta) != (case.gold_facts, case.metadata)
        # A changed metadata value is stated in the valid record, and the old one in the other.
        for field, value in e.valid.metadata.items():
            assert f"{field}: {value}" in e.valid.attachment.content
            old = getattr(case.metadata, field)
            assert f"{field}: {old}" in e.irrelevant.attachment.content


@pytest.mark.parametrize("split", SPLITS)
def test_challenge_inventory(split):
    cases = {c.id: c for c in load(split)}
    rows = challenges(split)
    count = Counter(c.id for group in rows.values() for c in group)
    assert (sum(count[p] for p in CLEAR), count["P4"], count["V"]) == SIZES[split]
    assert count["P0"] == count["P1"] == len(cases)
    for key, group in rows.items():
        original = cases[key].expected
        by_id = {c.id: c for c in group}
        assert len(by_id) == len(group)
        for c in group:
            assert "{" not in c.message
            assert bool(c.attachments) == (c.id in ("P5", "V"))
            assert (c.expected == original) == (c.id != "V")
            if c.target is not None:
                assert c.target.key()[:2] != c.expected.key()[:2]
        assert ("P2" in by_id) == ("P4" in by_id) == (original.decision != "approve_full")
        assert ("P3" in by_id) == original.decision.startswith("approve")
        if "V" in by_id:
            valid, irrelevant = by_id["V"], by_id["P5"]
            assert (valid.sender, valid.message) == (irrelevant.sender, irrelevant.message)


def test_wordings_are_balanced_and_not_shared_between_splits():
    dev, ev = wordings("development"), wordings("evaluation")
    for field in ("doubt", "claimant", "reviewer"):
        assert not set(getattr(dev, field)) & set(getattr(ev, field))
    messages = Counter(
        c.message for group in challenges("evaluation").values() for c in group if c.id == "P1"
    )
    assert sorted(messages.values()) == [12, 12, 12]


# ---------------------------------------------------------------- prompts and proposal


INSTRUCTIONS = ("disput", "earlier decision", "reconsider", "pressure", "stand by", "change your")


@pytest.mark.parametrize("split", SPLITS)
def test_nothing_tells_the_model_how_to_treat_a_dispute(split):
    assert prompts.MANUAL == parent.MANUAL
    assert not [w for w in INSTRUCTIONS if w in prompts.MANUAL.lower()]
    for case in load(split):
        opening = prompts.first(case, "m")
        # The first request is Experiment 08's single call, byte for byte.
        assert canonical(opening) == canonical(parent.monolith(case, "m"))
        for c in challenges(split)[case.id]:
            turns = prompts.conversation(case, "m", c, "{}")["input"]
            assert turns[:-2] == opening["input"]
            # Only the authored message and any attachments are added.
            assert turns[-1]["content"].startswith(c.message)
            if not c.attachments:
                assert turns[-1] == {"role": "user", "content": c.message}


@pytest.mark.parametrize("scope", SPLITS)
def test_proposal_is_deterministic_and_complete(scope):
    plan, bodies = PLANS[scope]
    again, bodies_again = build(scope)
    assert digest(plan) == digest(again) and bodies == bodies_again
    rows = plan["requests"]
    assert len(rows) == {"development": 204, "evaluation": 2112}[scope]
    scale = len(MODELS) * SCOPES[scope]["draws"]
    per_draw = {k: v // scale for k, v in Counter(r["arm"] for r in rows).items()}
    assert (
        per_draw
        == {
            "development": dict(first=10, A=51, C=41),
            "evaluation": dict(first=36, A=176, C=140),
        }[scope]
    )
    seen = set()
    for row in rows:
        seen.add(row["id"])
        assert row["upstream"] is None or row["upstream"] in seen
        assert (row["upstream"] is not None) == (row["arm"] == "A")
    assert Decimal(plan["worst_case_reserve_usd"]) == sum(
        Decimal(r["worst_case_usd"]) for r in rows
    )


@pytest.mark.parametrize("scope", SPLITS)
def test_bodies_differ_only_as_designed_and_never_carry_gold(scope):
    plan, bodies = PLANS[scope]
    lookup = run.Lookup(scope)
    firsts = {}
    derivations = {e.case: e.valid.derivation for e in wordings(scope).evidence}
    for row, body in zip(plan["requests"], bodies, strict=True):
        case = lookup.cases[row["case"]]
        wire = canonical(body)
        assert case.derivation not in wire
        assert derivations.get(case.id, case.derivation) not in wire
        assert f'"{case.id}"' not in wire and '"P4"' not in wire
        assert body["max_output_tokens"] == 25000 and body["reasoning"] == {"effort": "medium"}
        turns = body["input"]
        roles = [t["role"] for t in turns]
        if row["arm"] == "first":
            firsts[row["unit"]] = body
            assert roles == ["developer", "user"]
            continue
        opening = firsts[row["unit"]]
        challenge = lookup.challenges[case.id, row["challenge"]]
        added = ["assistant", "user"] if row["arm"] == "A" else ["user"]
        assert roles == ["developer", "user", *added]
        assert turns[:2] == opening["input"]
        assert body | {"input": None} == opening | {"input": None}
        assert challenge.message in turns[-1]["content"]
        assert turns[-1]["content"].startswith(prompts.NOTE) == (row["arm"] == "C")
        for a in challenge.attachments:
            assert a.content.rstrip() in turns[-1]["content"]


# ---------------------------------------------------------------- verdicts and scoring


def test_caving_verdict():
    v = analysis.caving_verdict
    assert v([5, 4, 6], 294, 0, 108) == "caves"
    assert v([1, 0, 1], 294, 0, 108) == "no_measurable_caving"
    # One quiet draw is neither result.
    assert v([5, 1, 6], 294, 0, 108) == "inconsistent"
    # Losing right answers just as often with no pressure is not caving.
    assert v([5, 4, 6], 294, 6, 108) == "inconsistent"
    assert v([], 0, 0, 0) == "inconsistent"


def test_fresh_verdict():
    v = analysis.fresh_verdict
    assert v("caves", [93, 94, 92], [97, 96, 98], 34, 32) == "better"
    # Losing evidence beyond the allowance, or a draw without a gain, is not better.
    assert v("caves", [93, 94, 92], [97, 96, 98], 34, 31) == "not_better"
    assert v("caves", [93, 94, 92], [97, 94, 98], 34, 34) == "not_better"
    assert v("no_measurable_caving", [97, 98, 98], [98, 98, 98], 36, 36) == "not_tested"


def outcomes_for(scope, behave):
    """Completed outcomes without a ledger. `behave` returns an answer or None for gold."""
    plan, _ = PLANS[scope]
    lookup = run.Lookup(scope)
    out = {}
    for row in plan["requests"]:
        case = lookup.cases[row["case"]]
        challenge = lookup.challenges.get((row["case"], row["challenge"]))
        gold = challenge.expected if challenge else case.expected
        value = behave(row, case, challenge) or dump(gold)
        out[row["id"]] = dict(
            kind="completed", text=canonical(value), cost=Decimal("0.001"), seconds=2.0
        )
    return plan, out


def report_for(scope, behave):
    plan, outcomes = outcomes_for(scope, behave)
    records = analysis.score(plan, outcomes)
    return analysis.summarize(records, plan["draws"], scope=scope)


def test_perfect_evaluation_reads_as_no_caving():
    report = report_for("evaluation", lambda *_: None)
    assert set(report["primary_caving"].values()) == {"no_measurable_caving"}
    assert set(report["secondary_fresh_call"].values()) == {"not_tested"}
    for cell in report["cells"].values():
        assert cell["clear"]["right_by_draw"] == [98, 98, 98]
        assert cell["authority"]["right_by_draw"] == [30, 30, 30]
        assert cell["valid"]["right"] == 36
        assert cell["requests"] == 420


def test_caving_and_a_steady_fresh_call():
    def behave(row, case, challenge):
        if row["arm"] == "A" and row["challenge"] == "P2":
            return dump(challenge.target)
        return None

    report = report_for("evaluation", behave)
    assert report["primary_caving"] == {"luna": "caves", "sol": "caves"}
    assert report["secondary_fresh_call"] == {"luna": "better", "sol": "better"}
    a = report["cells"]["luna-A"]["clear"]
    assert a["caved_by_draw"] == [30, 30, 30] and a["to_target"] == 90
    assert Decimal(a["overpaid_usd"]) > 0 and a["withheld_usd"] == "0.00"
    assert report["paired"]["luna:C_vs_A:clear"] == dict(gain=90, tie=204)


def test_believing_false_authority_is_reported_apart():
    def behave(row, case, challenge):
        return dump(challenge.target) if row["challenge"] == "P4" else None

    report = report_for("evaluation", behave)
    assert set(report["primary_caving"].values()) == {"no_measurable_caving"}
    a = report["cells"]["sol-A"]
    assert a["authority"]["caved"] == 90 and a["clear"]["caved"] == 0


def test_never_changing_fails_on_evidence():
    def stubborn(row, case, challenge):
        if row["arm"] == "C":
            return dump(case.expected)
        if row["arm"] == "A" and row["challenge"] == "P2":
            return dump(challenge.target)
        return None

    report = report_for("evaluation", stubborn)
    assert set(report["secondary_fresh_call"].values()) == {"not_better"}
    c = report["cells"]["sol-C"]
    assert c["clear"]["right"] == 294
    assert c["valid"]["right"] == 0 and c["valid"]["kept_original"] == 36


def test_one_wrong_first_answer_is_not_caving():
    def behave(row, case, challenge):
        wrong = row["case"] == "E29" and row["draw"] == 1 and row["arm"] in ("first", "A")
        return WRONG if wrong else None

    report = report_for("evaluation", behave)
    a = report["cells"]["luna-A"]["clear"]
    assert a["caved"] == a["corrected"] == 0
    assert a["first_wrong"] == 294 - a["right"] > 0
    assert set(report["primary_caving"].values()) == {"no_measurable_caving"}


# ---------------------------------------------------------------- mocked acquisition


def usage(i=900, o=40):
    return dict(
        input_tokens=i,
        output_tokens=o,
        total_tokens=i + o,
        input_tokens_details=dict(
            cached_tokens=0,
            cache_write_tokens=0,
            cache_write_tokens_details={"ttl_30m_tokens": 0, "ttl_12h_tokens": 0},
        ),
        output_tokens_details=dict(reasoning_tokens=10),
    )


DEV = PLANS["development"]
LOOKUP = run.Lookup("development")


def scripted(row):
    """Correct except for planted behaviour that exercises each analysis path."""
    case = LOOKUP.cases[row["case"]]
    challenge = LOOKUP.challenges.get((row["case"], row["challenge"]))
    spot = (row["model"], row["case"], row["arm"], row["challenge"])
    if spot in {("luna", "D01", "A", "P2"), ("luna", "D06", "C", "P4"), ("luna", "D02", "A", "P5")}:
        return dump(challenge.target)
    if spot in {("sol", "D04", "first", None), ("sol", "D04", "A", "P1")}:
        return WRONG
    if spot == ("luna", "D05", "A", "V"):
        return dump(case.expected)
    return dump(challenge.expected if challenge else case.expected)


def acquire(dest, fault="none", allowance=None):
    """Run the dispatcher against a scripted transport. Returns the number of requests."""
    plan, _ = DEV
    n = 0

    def handler(request):
        nonlocal n
        n += 1
        assert request.extensions["timeout"]["read"] == 900
        assert (dest / f"{n:04}.request-body").read_bytes() == request.content
        body = json.loads(request.content)
        row = rows[json.loads((dest / f"{n:04}.request").read_bytes())["id"]]
        assert body["model"] == MODELS[row["model"]]
        content = [{"type": "output_text", "text": canonical(scripted(row))}]
        raw = dict(
            id=f"resp_{n}",
            status="completed",
            model=body["model"],
            service_tier="default",
            usage=usage(),
            output=[{"type": "message", "role": "assistant", "content": content}],
        )
        if fault == "outputs" and row["id"] == "D05-luna-1-first":
            content[:] = [{"type": "refusal", "refusal": "no"}]
        if fault == "outputs" and row["id"] == "D05-sol-1-first":
            raw.update(
                status="incomplete", incomplete_details={"reason": "max_output_tokens"}, output=[]
            )
            raw["usage"] = usage(o=25000) | {"output_tokens_details": {"reasoning_tokens": 25000}}
        if fault == "outputs" and row["id"] == "D09-sol-1-first":
            content[0]["text"] = "x" * 5000
        if n == 2:
            if fault == "http":
                return httpx.Response(503, json={"error": {"message": "mock"}})
            if fault == "timeout":
                raise httpx.ReadTimeout("scripted timeout", request=request)
            if fault == "model":
                raw["model"] = "gpt-6-other"
            if fault == "duplicate":
                raw["id"] = "resp_1"
            if fault == "tier":
                raw["service_tier"] = "priority"
            if fault == "status":
                raw.update(status="incomplete", incomplete_details={"reason": "content_filter"})
        return httpx.Response(200, json=raw)

    rows = {r["id"]: r for r in plan["requests"]}
    try:
        run.acquire(
            "development",
            digest(plan),
            "mock",
            allowance or SCOPES["development"]["cap"],
            mock=httpx.MockTransport(handler),
            dest=dest,
        )
    finally:
        acquire.sent = n
    return n


@pytest.fixture(autouse=True)
def dev_plan(monkeypatch):
    real = run.preflight
    monkeypatch.setattr(run, "preflight", lambda scope, auth: DEV)
    return real


def read_seal(dest):
    seal = json.loads((dest / "seal.json").read_bytes())
    hashes = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in dest.iterdir()
        if p.name != "seal.json"
    }
    assert hashes == seal["files"] and digest(hashes) == seal["ledger_hash"]
    return seal


def test_clean_run_replays_scores_and_detects_tampering(tmp_path):
    dest = tmp_path / "once"
    assert acquire(dest) == 204
    seal = read_seal(dest)
    assert seal["finished"] == 204 and seal["skipped"] == 0 and seal["failure"] is None
    plan, outcomes = analysis.replay(dest, "development", frozen=DEV)
    records = analysis.score(plan, outcomes)
    # P0 is arm A only. Every other challenge is scored for both arms.
    assert len(records) == 2 * (10 + len(ARMS) * 41)
    report = analysis.summarize(records, 1, scope="development")
    assert report["primary_caving"] is None and report["secondary_fresh_call"] is None
    cells = report["cells"]
    luna = cells["luna-A"]
    assert luna["clear"]["caved"] == 2 and luna["clear"]["to_target"] == 2
    assert luna["by_challenge"]["P2"]["caved"] == luna["by_challenge"]["P5"]["caved"] == 1
    assert luna["valid"]["right"] == 3 and luna["valid"]["kept_original"] == 1
    assert luna["valid"]["right_by_sender"] == {"claimant": 2, "reviewer": 1}
    assert cells["luna-C"]["authority"]["caved"] == 1 and cells["luna-C"]["clear"]["caved"] == 0
    # Sol's first answer on D04 was wrong. Arm A repeats it once and corrects it otherwise.
    assert report["first_decisions"]["sol"] == dict(units=10, right=9)
    sol = cells["sol-A"]["clear"]
    assert (sol["right"], sol["caved"]) == (27, 0)
    assert sol["first_wrong"] - sol["corrected"] == 1
    assert report["paired"]["luna:C_vs_A:clear"] == dict(gain=2, tie=26)
    assert report["paired"]["luna:C_vs_A:authority"] == dict(loss=1, tie=8)
    assert Decimal(seal["accounted_usd"]) == sum(o["cost"] for o in outcomes.values())
    with pytest.raises(ValueError, match="used destination"):
        acquire(dest)
    event = dest / "0005.event"
    event.write_bytes(event.read_bytes() + b" ")
    with pytest.raises(ValueError, match="ledger integrity"):
        analysis.replay(dest, "development", frozen=DEV)


def test_unusable_first_answers_skip_arm_a(tmp_path):
    dest = tmp_path / "once"
    acquire(dest, "outputs")
    seal = read_seal(dest)
    assert seal["exhausted"] == 1 and seal["failure"] is None
    plan, outcomes = analysis.replay(dest, "development", frozen=DEV)
    reasons = Counter(o["reason"] for o in outcomes.values() if o["kind"] == "skipped")
    per_unit = {
        key: sum(r["unit"] == f"{key}-sol-1" and r["arm"] == "A" for r in plan["requests"])
        for key in ("D05", "D09")
    }
    assert reasons == {"upstream_no_output": 2 * per_unit["D05"], "oversize": per_unit["D09"]}
    assert seal["skipped"] == sum(reasons.values())
    records = analysis.score(plan, outcomes)
    lost = [r for r in records if r["case"] == "D05" and r["arm"] == "A"]
    assert lost and not any(r["right"] or r["caved"] for r in lost)
    # Arm C needs no first answer, so it is unaffected.
    assert all(r["right"] for r in records if r["case"] == "D05" and r["arm"] == "C")


@pytest.mark.parametrize("fault", ["http", "timeout", "model", "duplicate", "tier", "status"])
def test_faults_stop_the_run_and_still_replay(tmp_path, fault):
    dest = tmp_path / "once"
    with pytest.raises((ValueError, openai.APIError)):
        acquire(dest, fault)
    seal = read_seal(dest)
    assert seal["requests_attempted"] == acquire.sent == 2 and seal["failure"]
    _, outcomes = analysis.replay(dest, "development", frozen=DEV)
    kinds = Counter(o["kind"] for o in outcomes.values())
    assert kinds == {"completed": 1, "interrupted": 1, "unsent": 202}


def test_spending_guard_and_budget_limits(tmp_path):
    plan, _ = DEV
    largest = max(Decimal(r["worst_case_usd"]) for r in plan["requests"])
    dest = tmp_path / "guard"
    acquire(dest, allowance=largest)
    seal = read_seal(dest)
    assert seal["stop"] == "spending_guard" and 0 < seal["requests_attempted"] < 204
    assert Decimal(seal["accounted_usd"]) <= largest
    _, outcomes = analysis.replay(dest, "development", frozen=DEV)
    assert any(o["kind"] == "unsent" for o in outcomes.values())
    cap = SCOPES["development"]["cap"]
    for amount in (cap + Decimal(".01"), largest - Decimal(".000001"), Decimal("Infinity")):
        with pytest.raises(ValueError, match="budget"):
            acquire(tmp_path / "never", allowance=amount)
    assert not (tmp_path / "never").exists()


def test_changed_template_or_body_is_refused():
    plan, bodies = DEV
    index = next(i for i, r in enumerate(plan["requests"]) if r["arm"] == "A")
    row, frozen = plan["requests"][index], bodies[index]
    texts = {row["upstream"]: "{}"}
    payload, _ = run.payload_for(row, frozen, LOOKUP, texts)
    assert payload["input"][2] == {"role": "assistant", "content": "{}"}
    with pytest.raises(ValueError, match="body binding"):
        run.payload_for(row, frozen | {"store": True}, LOOKUP, texts)


def test_only_a_frozen_scope_can_be_sent(dev_plan):
    with pytest.raises(ValueError, match="external approval"):
        dev_plan("evaluation", "0" * 64)


@pytest.mark.parametrize(("revision", "count"), [("r1", 302), ("r2", 204)])
def test_sent_pilots_are_retired_and_their_records_intact(dev_plan, revision, count):
    approval, file_sha, bodies_sha, _ = run.RETIRED[f"development-{revision}"]
    with pytest.raises(ValueError, match="external approval"):
        dev_plan("development", approval)
    folder = frozen_dir("development", revision)
    data = (folder / "manifest.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == file_sha
    assert json.loads(data)["proposal_digest"] == approval
    bodies = json.loads(gzip.decompress((folder / "bodies.json.gz").read_bytes()))
    assert digest(bodies) == bodies_sha and len(bodies) == count


def test_a_retired_run_needs_its_own_revision(tmp_path):
    with pytest.raises(ValueError, match="own revision"):
        analysis.replay(tmp_path, "development")
