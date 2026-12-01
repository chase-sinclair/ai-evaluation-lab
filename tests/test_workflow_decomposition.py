"""Offline tests for the workflow-decomposition experiment. No request leaves the process."""

import gzip
import hashlib
import json
import re
from collections import Counter
from decimal import Decimal

import httpx
import jsonschema
import openai
import pytest

from eval_lab.core.hashes import canonical, digest
from experiments.workflow_decomposition import analysis, prompts
from experiments.workflow_decomposition.cases import load, oracle_mismatches
from experiments.workflow_decomposition.grader import (
    exposure,
    extraction_diff,
    grade,
    parse_audit,
    parse_facts,
)
from experiments.workflow_decomposition.policy_engine import IncompleteFacts, evaluate
from experiments.workflow_decomposition.proposal import CALLS, MODELS, SCOPES, build, frozen_dir
from experiments.workflow_decomposition.schema import (
    AUDIT_SCHEMA,
    FACTS_SCHEMA,
    AuditOutput,
    ClaimFacts,
    ClaimMetadata,
)
from scripts import acquire_workflow_decomposition as run

# ---------------------------------------------------------------- policy engine


def meta(**kw) -> ClaimMetadata:
    base = dict(
        employee_level="IC",
        destination_tier="standard",
        submission_date="2026-10-01",
        preapproval_status="none",
        ytd_home_office_used_usd="0.00",
        prior_same_day_same_vendor_usd="0.00",
    )
    return ClaimMetadata(**(base | kw))


def item(amount, kind="food", personal=False):
    return dict(description="x", kind=kind, amount=amount, personal=personal)


def facts(items, **kw) -> ClaimFacts:
    base = dict(
        category="meal",
        currency="USD",
        expense_date="2026-09-30",
        receipt_type="itemized",
        line_items=[item(a) if isinstance(a, str) else a for a in items],
        tax="0.00",
        tip="0.00",
        attendee_count=1,
        external_attendee_count=0,
        cabin_class=None,
        flight_hours=None,
    )
    if kw.get("category", "meal") != "meal":
        base |= dict(attendee_count=None, external_attendee_count=None)
    return ClaimFacts.model_validate(base | kw)


def decide(f, m=None):
    out = evaluate(f, m or meta()).output
    return out.decision, out.approved_usd, out.triggered_rules


def test_tip_boundary():
    assert decide(facts(["40.00"], tip="8.00")) == ("approve_full", "48.00", [])
    assert decide(facts(["40.00"], tip="8.01")) == ("approve_partial", "48.00", ["R04"])


def test_late_submission_boundary():
    assert decide(facts(["10.00"]), meta(submission_date="2026-11-29"))[0] == "approve_full"
    assert decide(facts(["10.00"]), meta(submission_date="2026-11-30")) == (
        "escalate",
        "0.00",
        ["R01"],
    )


def test_receipt_threshold_boundary():
    ok = facts(["75.00"], category="ground_transport", receipt_type="summary_only")
    over = facts(["75.01"], category="ground_transport", receipt_type="summary_only")
    assert decide(ok)[0] == "approve_full"
    assert decide(over) == ("reject", "0.00", ["R02"])
    assert decide(facts(["10.00"], receipt_type="missing"))[0] == "approve_full"


def test_meal_overage_boundary_is_inclusive_deduction():
    # Solo standard cap 50.00: 75.00 is exactly 50% over, 75.01 is more.
    assert decide(facts(["75.00"])) == ("approve_partial", "50.00", ["R05"])
    assert decide(facts(["75.01"])) == ("escalate", "0.00", ["R05"])


def test_meal_kinds_and_caps():
    team = facts(["200.00"], attendee_count=3)
    client = facts(["200.00"], attendee_count=2, external_attendee_count=1)
    assert decide(team) == ("approve_partial", "195.00", ["R05"])
    assert decide(client)[0] == "approve_full"
    high = meta(destination_tier="high_cost")
    assert decide(facts(["74.00"]), high)[0] == "approve_full"


def test_alcohol_rules():
    beer = item("8.00", "alcohol")
    assert decide(facts(["20.00", beer]))[2] == ["R03"]
    team = facts(["30.00", beer], attendee_count=2)
    assert decide(team) == ("approve_partial", "30.00", ["R03"])
    client = facts(["30.00", item("81.00", "alcohol")], attendee_count=2, external_attendee_count=1)
    assert decide(client) == ("approve_partial", "110.00", ["R03"])


def test_tax_proration_and_half_up_rounding():
    # Tax 1.00 x 1/3 = 0.333..., rounds to 0.33. Tip cap uses eligible items only.
    f = facts(["10.00", item("20.00", "alcohol")], tax="1.00", tip="2.00")
    assert decide(f) == ("approve_partial", "12.33", ["R03"])
    # GBP 7.50 x 1.27 = 9.525, half-up to 9.53.
    taxi = facts(["7.50"], category="ground_transport", currency="GBP")
    assert decide(taxi) == ("approve_full", "9.53", [])


def test_conversion_before_room_cap():
    room = facts(
        [item("239.00", "room"), item("3.30", "room_tax")],
        category="lodging",
        currency="EUR",
    )
    assert decide(room) == ("approve_partial", "228.56", ["R06"])


def test_airfare_cabins():
    def ticket(cabin, hours):
        return facts(["500.00"], category="airfare", cabin_class=cabin, flight_hours=hours)

    assert decide(ticket("premium_economy", "6.0"))[0] == "approve_full"
    assert decide(ticket("premium_economy", "5.99"))[2] == ["R07"]
    assert decide(ticket("economy", "1.0"))[0] == "approve_full"
    vp = meta(employee_level="VP", preapproval_status="approved")
    assert decide(ticket("business", "2.0"), vp)[0] == "approve_full"
    assert decide(ticket("business", "9.0"), meta(employee_level="VP"))[2] == ["R07"]
    manager = meta(employee_level="Manager", preapproval_status="approved")
    assert decide(ticket("business", "9.0"), manager)[2] == ["R07"]


def test_preapproval_split_and_stipend():
    gear = facts(["251.00"], category="equipment")
    assert decide(gear) == ("escalate", "0.00", ["R11"])
    assert decide(gear, meta(preapproval_status="approved"))[0] == "approve_full"
    split = facts(["150.00"], category="software")
    assert decide(split, meta(prior_same_day_same_vendor_usd="100.00"))[0] == "approve_full"
    assert decide(split, meta(prior_same_day_same_vendor_usd="100.01"))[2] == ["R10"]
    home = facts(["200.00"], category="home_office")
    assert decide(home, meta(ytd_home_office_used_usd="400.00")) == (
        "approve_partial",
        "100.00",
        ["R08"],
    )
    assert decide(home, meta(ytd_home_office_used_usd="612.00")) == ("reject", "0.00", ["R08"])


def test_personal_items():
    spa = facts([item("50.00", "other", True)], category="other", tip="10.00")
    assert decide(spa) == ("reject", "0.00", ["R12"])
    mixed = facts(["30.00", item("10.00", "other", True)], tax="4.00")
    assert decide(mixed) == ("approve_partial", "33.00", ["R12"])


def test_precedence_lists_every_gate_but_no_deductions():
    late_bad = facts(["500.00"], category="airfare", cabin_class="business", flight_hours="3.0")
    assert decide(late_bad, meta(submission_date="2027-01-01")) == (
        "reject",
        "0.00",
        ["R01", "R07"],
    )
    late_meal = facts(["60.00", item("5.00", "alcohol")])
    assert decide(late_meal, meta(submission_date="2027-01-01")) == ("escalate", "0.00", ["R01"])


def test_incomplete_facts():
    with pytest.raises(IncompleteFacts):
        evaluate(facts(["10.00"], attendee_count=None), meta())
    with pytest.raises(IncompleteFacts):
        evaluate(facts(["10.00"], attendee_count=2, external_attendee_count=2), meta())
    with pytest.raises(IncompleteFacts):
        evaluate(facts(["10.00"], category="airfare"), meta())


def test_every_policy_constant_appears_in_the_manual():
    manual = prompts.POLICY
    for text in [
        "more than 60 days",
        "over $75.00",
        "$40.00 times the",
        "20% of eligible items",
        "| Solo | $50.00 | $75.00 |",
        "| Team | $65.00 | $90.00 |",
        "| Client | $100.00 | $135.00 |",
        "more than 50%",
        "$225.00",
        "$350.00",
        "6.0 or more",
        "$500.00",
        "$250.00",
        "| EUR | 1.08 |",
        "| GBP | 1.27 |",
        "| CAD | 0.73 |",
        "| JPY | 0.0067 |",
        "half up to the nearest cent",
    ]:
        assert text in manual, text


# ---------------------------------------------------------------- cases and schemas


@pytest.mark.parametrize("split", ["development", "evaluation"])
def test_cases_match_the_engine_and_cover_every_rule(split):
    cases = load(split)
    assert oracle_mismatches(split) == {}
    rules = {r for c in cases for r in c.expected.triggered_rules}
    assert rules == {"R01", "R02", "R03", "R04", "R05", "R06", "R07", "R08", "R10", "R11", "R12"}
    assert {c.expected.decision for c in cases} == {
        "approve_full",
        "approve_partial",
        "reject",
        "escalate",
    }
    assert {c.gold_facts.currency for c in cases} >= {"USD", "EUR", "GBP"}
    for case in cases:
        jsonschema.validate(case.gold_facts.model_dump(mode="json"), FACTS_SCHEMA)
        jsonschema.validate(case.expected.model_dump(mode="json"), AUDIT_SCHEMA)


def test_evaluation_decisions_and_splits():
    dev, ev = load("development"), load("evaluation")
    assert Counter(c.expected.decision for c in ev) == {
        "approve_full": 6,
        "approve_partial": 14,
        "reject": 8,
        "escalate": 8,
    }
    assert not {c.receipt_text for c in dev} & {c.receipt_text for c in ev}
    assert {c.gold_facts.currency for c in ev} == {"USD", "EUR", "GBP", "CAD", "JPY"}


def test_provider_schemas_match_the_validators():
    assert set(FACTS_SCHEMA["properties"]) == set(ClaimFacts.model_fields)
    assert set(FACTS_SCHEMA["required"]) == set(ClaimFacts.model_fields)
    assert set(AUDIT_SCHEMA["properties"]) == set(AuditOutput.model_fields)
    assert "R09" not in AUDIT_SCHEMA["properties"]["triggered_rules"]["items"]["enum"]


# ---------------------------------------------------------------- grader


GOOD = {"decision": "approve_partial", "approved_usd": "47.36", "triggered_rules": ["R04", "R03"]}


def test_strict_audit_parsing():
    assert parse_audit(json.dumps(GOOD)).value.key()[1] == Decimal("47.36")
    for text, failure in [
        ("", "no_output"),
        (None, "no_output"),
        ("```json\n" + json.dumps(GOOD) + "\n```", "malformed_json"),
        ("Decision: " + json.dumps(GOOD), "malformed_json"),
        (json.dumps(GOOD) + " done", "malformed_json"),
        ('{"decision":"reject","decision":"reject"}', "malformed_json"),
        (json.dumps(GOOD | {"note": "x"}), "schema_error"),
        (json.dumps(GOOD | {"approved_usd": "47.4"}), "schema_error"),
        (json.dumps(GOOD | {"approved_usd": 47.36}), "schema_error"),
        (json.dumps(GOOD | {"approved_usd": "-1.00"}), "schema_error"),
        (json.dumps(GOOD | {"triggered_rules": ["R03", "R03"]}), "schema_error"),
        (json.dumps(GOOD | {"triggered_rules": ["R09"]}), "schema_error"),
        (json.dumps(GOOD | {"decision": "approve"}), "schema_error"),
    ]:
        assert parse_audit(text).failure == failure, text


def test_grading_levels_and_exposure():
    expected = AuditOutput.model_validate(GOOD)
    assert grade(parse_audit(json.dumps(GOOD)), expected)["strict"]
    cent = parse_audit(json.dumps(GOOD | {"approved_usd": "47.35"}))
    assert grade(cent, expected) | {"paid": None} == dict(
        failure=None, decision=True, financial=False, strict=False, paid=None, error="wrong_amount"
    )
    rules = grade(parse_audit(json.dumps(GOOD | {"triggered_rules": ["R03"]})), expected)
    assert rules["financial"] and not rules["strict"] and rules["error"] == "wrong_rules"
    held = AuditOutput(decision="escalate", approved_usd="0.00", triggered_rules=["R05"])
    assert exposure(held, expected) == dict(
        overpaid=Decimal(0), underpaid=Decimal(0), withheld=Decimal("47.36")
    )
    over = AuditOutput(decision="approve_full", approved_usd="59.85", triggered_rules=[])
    assert exposure(over, expected)["overpaid"] == Decimal("12.49")
    assert exposure(None, expected)["withheld"] == Decimal("47.36")


def test_extraction_diff_ignores_order_and_descriptions():
    gold = load("development")[0].gold_facts
    shuffled = gold.model_dump(mode="json")
    shuffled["line_items"] = [
        i | {"description": "renamed"} for i in reversed(shuffled["line_items"])
    ]
    shuffled["tax"] = "3.6"
    assert extraction_diff(ClaimFacts.model_validate(shuffled), gold) == []
    shuffled["line_items"][0]["kind"] = "food"
    shuffled["attendee_count"] = 2
    diff = extraction_diff(ClaimFacts.model_validate(shuffled), gold)
    assert diff == ["line_items", "attendee_count"]
    assert parse_facts('{"category": "meal"}').failure == "schema_error"


# ---------------------------------------------------------------- proposal and prompts


@pytest.mark.parametrize("scope", list(SCOPES))
def test_proposal_is_deterministic_and_balanced(scope):
    plan, bodies = build(scope)
    again, bodies_again = build(scope)
    assert digest(plan) == digest(again) and bodies == bodies_again
    rows = plan["requests"]
    n = len(load(plan["split"])) * 2 * SCOPES[scope]["draws"]
    assert len(rows) == 4 * n == plan["request_ceiling"]
    assert Counter((r["model"], r["call"]) for r in rows) == {
        (m, c): n // 2 for m in MODELS for c in CALLS
    }
    assert [r["draw"] for r in rows] == sorted(r["draw"] for r in rows)
    for i in range(0, len(rows), 4):
        unit = rows[i : i + 4]
        assert [r["call"] for r in unit] == list(CALLS)
        assert unit[2]["upstream"] == unit[0]["id"] and unit[3]["upstream"] == unit[1]["id"]
    assert Decimal(plan["worst_case_reserve_usd"]) == sum(
        Decimal(r["worst_case_usd"]) for r in rows
    )


@pytest.mark.parametrize("scope", list(SCOPES))
def test_bodies_never_carry_gold(scope):
    plan, bodies = build(scope)
    cases = {c.id: c for c in load(plan["split"])}
    for row, body in zip(plan["requests"], bodies, strict=True):
        case = cases[row["case"]]
        wire = canonical(body)
        assert case.derivation not in wire
        assert canonical(case.gold_facts.model_dump(mode="json")) not in wire
        assert body["max_output_tokens"] == 25000 and body["reasoning"] == {"effort": "medium"}
        assert body["text"]["format"]["strict"] is True
        dev, user = body["input"][0]["content"], json.loads(body["input"][1]["content"])
        if row["call"] == "X":
            assert "R01" not in dev and "Reject and escalate" not in dev
            assert set(user) == {"claim"}
        else:
            assert dev.startswith(prompts.MANUAL)
            assert user["claim_metadata"] == case.metadata.model_dump(mode="json")


# ---------------------------------------------------------------- mocked acquisition


def usage(i=900, o=40, read=0, write=0):
    return dict(
        input_tokens=i,
        output_tokens=o,
        total_tokens=i + o,
        input_tokens_details=dict(
            cached_tokens=read,
            cache_write_tokens=write,
            cache_write_tokens_details={"ttl_30m_tokens": write, "ttl_12h_tokens": 0},
        ),
        output_tokens_details=dict(reasoning_tokens=10),
    )


CASES = {c.id: c for c in load("development")}
WRONG = {"decision": "approve_full", "approved_usd": "1.00", "triggered_rules": []}


def identify(body):
    developer = body["input"][0]["content"]
    call = next(c for c, t in prompts.TASKS.items() if developer.endswith(t))
    user = json.loads(body["input"][1]["content"])
    claim = user.get("claim")
    if claim is None:
        # Adjudication sees facts only: match on the metadata and the extracted date.
        case = next(
            c
            for c in CASES.values()
            if c.metadata.model_dump(mode="json") == user["claim_metadata"]
            and c.gold_facts.expense_date == user["claim_facts"]["expense_date"]
        )
    else:
        case = next(c for c in CASES.values() if c.employee_note == claim["employee_note"])
    model = next(k for k, v in MODELS.items() if v == body["model"])
    return call, case, model, user


def scripted(call, case, model, user):
    """Correct except for planted errors that exercise every analysis path."""
    gold = case.expected.model_dump(mode="json")
    if call == "A":
        return WRONG if (model, case.id) in {("luna", "D01"), ("luna", "D03")} else gold
    if call == "D":
        if (model, case.id) == ("luna", "D01"):
            return gold  # fix
        if (model, case.id) == ("luna", "D02"):
            return WRONG  # regression
        return json.loads(user["draft_decision"])
    if call == "X":
        f = case.gold_facts.model_dump(mode="json")
        if (model, case.id) == ("luna", "D01"):
            for i in f["line_items"]:
                i["kind"] = "food"  # the beer is missed: C goes wrong
        return f
    if (model, case.id) == ("sol", "D04"):
        return WRONG
    return gold


@pytest.fixture
def dev_plan(monkeypatch):
    frozen = build("development")
    monkeypatch.setattr(run, "preflight", lambda scope, auth: frozen)
    return frozen


FAULTS = [
    "none",
    "exhaust",
    "refusal",
    "bad_facts",
    "guard",
    "http",
    "timeout",
    "model",
    "duplicate",
    "tier",
    "status",
]


@pytest.mark.parametrize("fault", FAULTS)
def test_acquisition_and_replay(tmp_path, dev_plan, fault):
    plan, bodies = dev_plan
    auth = digest(plan)
    dest = tmp_path / "once"
    n = 0

    def handler(request):
        nonlocal n
        n += 1
        assert request.extensions["timeout"]["read"] == 900
        assert (dest / f"{n:03}.request-body").read_bytes() == request.content
        body = json.loads(request.content)
        call, case, model, user = identify(body)
        content = [{"type": "output_text", "text": canonical(scripted(call, case, model, user))}]
        raw = dict(
            id=f"resp_{n}",
            status="completed",
            model=body["model"] + ("-2026-10-01" if model == "sol" else ""),
            service_tier="default",
            usage=usage(),
            output=[{"type": "message", "role": "assistant", "content": content}],
        )
        first = n == 1
        if fault == "exhaust" and first:
            raw.update(
                status="incomplete", incomplete_details={"reason": "max_output_tokens"}, output=[]
            )
            raw["usage"] = usage(o=25000) | {"output_tokens_details": {"reasoning_tokens": 25000}}
        if fault == "refusal" and call == "X" and case.id == "D05":
            content[:] = [{"type": "refusal", "refusal": "no"}]
        if fault == "bad_facts" and call == "X" and case.id == "D05":
            content[0]["text"] = content[0]["text"].replace('"64.50"', '"64,50"')
        if n == 2:
            if fault == "http":
                return httpx.Response(503, json={"error": {"message": "mock"}})
            if fault == "timeout":
                raise httpx.ReadTimeout("scripted timeout", request=request)
            if fault == "model":
                raw["model"] = "gpt-6-luna" if model == "sol" else "gpt-6.1-sol"
            if fault == "duplicate":
                raw["id"] = "resp_1"
            if fault == "tier":
                raw["service_tier"] = "priority"
            if fault == "status":
                raw.update(status="incomplete", incomplete_details={"reason": "content_filter"})
        return httpx.Response(200, json=raw)

    largest = max(Decimal(r["worst_case_usd"]) for r in plan["requests"])
    allowance = largest if fault == "guard" else SCOPES["development"]["cap"]

    def invoke():
        run.acquire(
            "development", auth, "mock", allowance, mock=httpx.MockTransport(handler), dest=dest
        )

    clean = fault in ("none", "exhaust", "refusal", "bad_facts", "guard")
    if clean:
        invoke()
    else:
        with pytest.raises((ValueError, openai.APIError)):
            invoke()
    seal = json.loads((dest / "seal.json").read_bytes())
    hashes = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in dest.iterdir()
        if p.name != "seal.json"
    }
    assert hashes == seal["files"] and digest(hashes) == seal["ledger_hash"]
    assert (seal["failure"] is None) == clean
    assert n == seal["requests_attempted"]

    replayed, outcomes = analysis.replay(dest, "development", frozen=dev_plan)
    kinds = Counter(o["kind"] for o in outcomes.values())
    graded = analysis.score(replayed, outcomes)
    report = analysis.summarize(graded, 1)
    assert sum(c["units"] for c in report["cells"].values()) == 80
    if fault == "none":
        assert kinds == {"completed": 80} and seal["skipped"] == 0
        cells = report["cells"]
        assert cells["luna-A"]["financial"] == 8 and cells["sol-A"]["financial"] == 10
        assert cells["luna-D"]["financial"] == 8  # one fix, one regression
        assert cells["luna-C"]["financial"] == 9 and cells["sol-C"]["financial"] == 10
        # Scripted adjudication ignores its facts, so luna-B survives the missed beer.
        assert cells["sol-B"]["financial"] == 9 and cells["luna-B"]["financial"] == 10
        assert report["critique_transitions"]["luna"] == dict(
            fix=1, regression=1, both_right=7, both_wrong=1
        )
        assert report["paired"]["luna:C_vs_A"] == dict(gain=1, tie=9)
        assert report["paired"]["luna-C_vs_sol-A"] == dict(loss=1, tie=9)
        assert report["extraction_field_errors"]["luna"] == {"line_items": 1}
        assert report["extraction_vs_adjudication"]["luna"] == {
            "facts_equivalent|B_right": 9,
            "facts_wrong|B_right": 1,
        }
        # Sol ties at 10 of 10, so it is inconclusive at the ceiling rather than not held.
        primary = report["primary_criterion"]
        assert primary["by_model"] == {"luna": "held", "sol": "inconclusive_ceiling"}
        assert primary["verdict"] == "inconclusive_ceiling" and primary["held"] is False
        headline = report["headline_secondary"]
        assert (headline["luna_C_financial"], headline["sol_A_financial"]) == (9, 10)
        assert headline["paired"] == dict(loss=1, tie=9)
        assert Decimal(headline["cost_ratio_luna_C_to_sol_A"]) == (
            Decimal(cells["luna-C"]["usage_cost_usd"]) / Decimal(cells["sol-A"]["usage_cost_usd"])
        ).quantize(Decimal("0.0001"))
        assert cells["luna-A"]["withheld_usd"] == "0.00"
        # Each request costs the same mock usage, so arms B and D cost twice arm A.
        assert Decimal(cells["luna-B"]["usage_cost_usd"]) == 2 * Decimal(
            cells["luna-A"]["usage_cost_usd"]
        )
        assert Decimal(seal["accounted_usd"]) == sum(
            o["cost"] for o in outcomes.values() if "cost" in o
        )
    if fault == "exhaust":
        assert kinds["output_exhaustion"] == 1 and kinds["skipped"] == 1
        unit = graded[plan["requests"][0]["unit"]]
        assert unit["arms"]["A"]["failure"] == "output_exhaustion"
        assert unit["arms"]["D"]["failure"] == "upstream_no_output"
    if fault in ("refusal", "bad_facts"):
        unit = next(u for u in graded.values() if u["case"] == "D05" and u["model"] == "luna")
        reason = "upstream_no_output" if fault == "refusal" else "upstream_schema_error"
        assert unit["arms"]["B"]["failure"] == reason
        assert unit["arms"]["C"]["failure"].startswith("upstream_")
        assert seal["skipped"] == 2
    if fault == "guard":
        assert seal["stop"] == "spending_guard" and 0 < n < 80 and kinds["unsent"] > 0
        assert Decimal(seal["accounted_usd"]) <= allowance
    if not clean:
        assert n == 2 and kinds["unsent"] == 78 and kinds["interrupted"] == 1
    with pytest.raises((ValueError, openai.APIError)):
        invoke()


def test_replay_detects_tampering(tmp_path, dev_plan):
    plan, _ = dev_plan
    dest = tmp_path / "once"

    def handler(request):
        body = json.loads(request.content)
        call, case, model, user = identify(body)
        text = canonical(scripted(call, case, model, user))
        n = len(list(dest.glob("*.request")))
        return httpx.Response(
            200,
            json=dict(
                id=f"resp_{n}",
                status="completed",
                model=body["model"],
                service_tier="default",
                usage=usage(),
                output=[{"type": "message", "content": [{"type": "output_text", "text": text}]}],
            ),
        )

    run.acquire(
        "development",
        digest(plan),
        "mock",
        SCOPES["development"]["cap"],
        mock=httpx.MockTransport(handler),
        dest=dest,
    )
    analysis.replay(dest, "development", frozen=dev_plan)
    event = dest / "005.event"
    event.write_bytes(event.read_bytes() + b" ")
    with pytest.raises(ValueError, match="ledger integrity"):
        analysis.replay(dest, "development", frozen=dev_plan)


def test_no_authority_or_budget(tmp_path, dev_plan):
    plan, _ = dev_plan
    largest = max(Decimal(r["worst_case_usd"]) for r in plan["requests"])

    def forbidden(request):
        pytest.fail("unapproved HTTP")

    cap = SCOPES["development"]["cap"]
    for amount in [cap + Decimal(".01"), largest - Decimal(".000001"), Decimal("Infinity")]:
        with pytest.raises(ValueError):
            run.acquire(
                "development",
                digest(plan),
                "mock",
                amount,
                mock=httpx.MockTransport(forbidden),
                dest=tmp_path / "once",
            )
        assert not (tmp_path / "once").exists()


def test_unfrozen_scope_cannot_be_sent():
    with pytest.raises(ValueError, match="external approval"):
        run.preflight("evaluation", "0" * 64)


def test_sent_development_pilot_is_retired_and_its_record_intact():
    assert "development" not in run.APPROVALS
    with pytest.raises(ValueError, match="external approval"):
        run.preflight("development", run.RETIRED["development"][0])
    approval, file_sha, bodies_sha, revision = run.RETIRED["development"]
    folder = frozen_dir("development")
    data = (folder / "manifest.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == file_sha
    assert json.loads(data)["proposal_digest"] == approval
    bodies = json.loads(gzip.decompress((folder / "bodies.json.gz").read_bytes()))
    assert digest(bodies) == bodies_sha and len(bodies) == 80
    assert re.fullmatch(r"[0-9a-f]{40}", revision)


def test_ceiling_rule():
    v = analysis.primary_verdict
    assert v([30, 31, 29], [28, 30, 27], 36) == "held"
    assert v([36, 36, 36], [36, 36, 36], 36) == "inconclusive_ceiling"
    assert v([35, 36, 36], [35, 35, 36], 36) == "inconclusive_ceiling"
    # A tie below the ceiling, or any draw where C loses, is not held.
    assert v([34, 36, 36], [34, 35, 35], 36) == "not_held"
    assert v([35, 36, 36], [36, 35, 35], 36) == "not_held"
    assert v([], [], 36) == "not_held"
    o = analysis.overall_verdict
    assert o({"luna": "held", "sol": "held"}) == "held"
    assert o({"luna": "held", "sol": "inconclusive_ceiling"}) == "inconclusive_ceiling"
    assert o({"luna": "not_held", "sol": "inconclusive_ceiling"}) == "not_held"


def test_frozen_evaluation_matches_sources():
    plan, bodies = run.preflight("evaluation", run.APPROVALS["evaluation"][0])
    assert digest(plan) == run.APPROVALS["evaluation"][0] and len(bodies) == 864
    assert plan["proposed_cap_usd"] == "5.00" and plan["draws"] == 3
