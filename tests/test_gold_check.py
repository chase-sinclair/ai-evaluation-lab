"""Offline tests for the independent gold check. Mock outcomes test the software only."""

import json
from decimal import Decimal

import httpx
import jsonschema
import pytest

from eval_lab.core.hashes import canonical, digest
from experiments.workflow_decomposition import gold_check as gc
from experiments.workflow_decomposition.cases import load
from scripts import acquire_gold_check as run

CASES = {c.id: c for c in load("evaluation")}
FROZEN = gc.build()


def answer(case, **override):
    value = {
        "working": "steps",
        "facts": case.gold_facts.model_dump(mode="json"),
        "decision": case.expected.model_dump(mode="json"),
    }
    return value | override


def test_bodies_are_blinded_and_bounded():
    plan, bodies = FROZEN
    assert len(bodies) == 36 == plan["request_ceiling"]
    for row, body in zip(plan["requests"], bodies, strict=True):
        case = CASES[row["case"]]
        text = canonical(body)
        assert case.id not in text and case.derivation not in text
        assert canonical(case.gold_facts.model_dump(mode="json")) not in text
        assert body["store"] is False and body["stream"] is False
        assert body["generation_config"] == {"thinking_level": "high", "max_output_tokens": 32768}
        assert json.loads(body["input"]) == {
            "claim": case.submission(),
            "claim_metadata": case.metadata.model_dump(mode="json"),
        }
        assert gc.bound(body) == row["input_bound"]
        assert Decimal(row["worst_case_usd"]) == gc.reserve(row["input_bound"])


def test_freeze_is_deterministic(tmp_path):
    plan = gc.write(tmp_path / "a")
    gc.write(tmp_path / "b")
    for name in ("manifest.json", "bodies.json.gz"):
        assert (tmp_path / "a" / name).read_bytes() == (tmp_path / "b" / name).read_bytes()
    assert digest(plan) == digest(gc.build()[0])
    assert Decimal(plan["worst_case_reserve_usd"]) < Decimal(36)


@pytest.mark.parametrize("case_id", sorted(CASES))
def test_gold_answer_fits_the_provider_schema(case_id):
    value = answer(CASES[case_id])
    jsonschema.validate(value, gc.SCHEMA)
    parsed, failure = gc.parse(json.dumps(value))
    assert failure is None and parsed.decision == CASES[case_id].expected


def test_charge_prices_thinking_as_output_and_rejects_bad_usage():
    usage = dict(
        total_input_tokens=4000, total_output_tokens=500, total_thought_tokens=3000
    ) | dict(total_tokens=7500)
    cost, billed_in, billed_out = gc.charge({"usage": usage})
    assert (billed_in, billed_out) == (4000, 3500)
    assert cost == Decimal("0.0645")
    with pytest.raises(ValueError, match="usage arithmetic"):
        gc.charge({"usage": usage | {"total_tokens": 7000}})
    with pytest.raises(ValueError, match="usage fields"):
        gc.charge({"usage": usage | {"total_input_tokens": None}})
    with pytest.raises(ValueError, match="usage missing"):
        gc.charge({})


def test_output_text_ignores_thoughts():
    raw = {
        "steps": [
            {"type": "thought", "signature": "x"},
            {"type": "model_output", "content": [{"type": "text", "text": '{"a":'}]},
            {"type": "model_output", "content": [{"type": "text", "text": "{}"}]},
        ]
    }
    assert gc.output_text(raw) == "{}"
    assert gc.output_text({"outputs": [{"type": "text", "text": "ok"}]}) == "ok"
    assert gc.output_text({}) == ""


def test_compare_classifies_disagreements():
    case = CASES["E01"]
    agree = gc.compare(case, gc.GoldAnswer.model_validate(answer(case)), None)
    assert agree["verdict"] == "agree" and agree["model_self_consistent"]
    wrong = answer(case, decision=case.expected.model_dump(mode="json") | {"approved_usd": "1.00"})
    assert gc.compare(case, gc.GoldAnswer.model_validate(wrong), None)["verdict"] == (
        "disagree_application"
    )
    assert gc.compare(case, None, "malformed_json")["verdict"] == "no_answer"


def respond(fault, n, case, payload):
    usage = dict(
        total_input_tokens=3900,
        total_output_tokens=600,
        total_thought_tokens=2400,
        total_tokens=6900,
        total_tool_use_tokens=0,
    )
    value = answer(case)
    if n == 2:  # a planted disagreement
        value["decision"] = value["decision"] | {"approved_usd": "0.01"}
    # Shaped like the live response of December 1, 2026: store false, so no ID.
    raw = {
        "object": "interaction",
        "model": gc.MODEL,
        "service_tier": "standard",
        "status": "completed",
        "steps": [
            {"type": "thought", "signature": "sig"},
            {"type": "model_output", "content": [{"type": "text", "text": json.dumps(value)}]},
        ],
        "usage": usage,
    }
    if fault == "incomplete" and n == 3:
        raw["status"] = "incomplete"
        raw["steps"] = raw["steps"][:1]
        raw["usage"] = usage | {"total_output_tokens": 0, "total_tokens": 3900 + 32768}
        raw["usage"]["total_thought_tokens"] = 32768
    if fault == "duplicate" and n in (3, 4):
        raw["id"] = "v1_0003"
    if fault == "tier" and n == 4:
        raw["service_tier"] = "priority"
    if fault == "model" and n == 4:
        raw["model"] = "gemini-4-argon"
    if fault == "overrun" and n == 4:
        raw["usage"] = usage | {"total_thought_tokens": 40000, "total_tokens": 3900 + 40600}
    if fault == "http" and n == 5:
        return httpx.Response(503, json={"error": {"code": 503, "message": "overloaded"}})
    return httpx.Response(200, json=raw)


def mocked(tmp_path, monkeypatch, fault="none", allowance=gc.CAP):
    monkeypatch.setattr(run, "preflight", lambda auth: FROZEN)
    rows, bodies = FROZEN[0]["requests"], FROZEN[1]
    by_input = {b["input"]: CASES[r["case"]] for r, b in zip(rows, bodies, strict=True)}
    seen, replies = [], []

    def handler(request):
        assert request.headers["x-goog-api-key"] == "test-key"
        payload = json.loads(request.content)
        seen.append(payload)
        if fault == "replay" and len(seen) == 4:
            return httpx.Response(200, content=replies[-1].content)
        replies.append(respond(fault, len(seen), by_input[payload["input"]], payload))
        return replies[-1]

    dest = tmp_path / "run"
    error = None
    try:
        run.acquire(
            digest(FROZEN[0]),
            "mock",
            allowance,
            mock=httpx.MockTransport(handler),
            dest=dest,
            key="test-key",
        )
    except ValueError as exc:
        error = str(exc)
    return dest, error, seen


def test_clean_mock_run_seals_and_reviews(tmp_path, monkeypatch):
    dest, error, seen = mocked(tmp_path, monkeypatch)
    assert error is None and len(seen) == 36
    seal = json.loads((dest / "seal.json").read_text())
    assert seal["finished"] == 36 and seal["failure"] is None
    assert (
        Decimal(seal["accounted_usd"]) == 36 * (Decimal("3900") * 3 + Decimal("3000") * 15) / 10**6
    )
    out = gc.review(dest, frozen=FROZEN)
    assert out["summary"]["verdicts"] == {"agree": 35, "disagree_application": 1}
    assert len(out["summary"]["needs_owner"]) == 1
    text = (dest / "review.md").read_text(encoding="utf-8")
    assert "disagree_application" in text and "Hand derivation" in text
    assert not any(
        "test-key" in p.read_text(encoding="utf-8", errors="ignore") for p in dest.iterdir()
    )


@pytest.mark.parametrize(
    ("fault", "message", "attempted"),
    [
        ("incomplete", None, 36),
        ("duplicate", "response ID", 4),
        ("replay", "response replay", 4),
        ("tier", "service tier", 4),
        ("model", "served model", 4),
        ("overrun", "output bound", 4),
        ("http", "provider status 503", 5),
    ],
)
def test_faults_fail_closed_and_still_review(tmp_path, monkeypatch, fault, message, attempted):
    dest, error, seen = mocked(tmp_path, monkeypatch, fault)
    assert error == message
    seal = json.loads((dest / "seal.json").read_text())
    assert seal["requests_attempted"] == attempted == len(seen)
    assert seal["failure"] == message
    out = gc.review(dest, frozen=FROZEN)
    assert out["summary"]["requests"] == attempted
    if fault == "incomplete":
        assert out["summary"]["verdicts"]["no_answer"] == 1
    else:
        assert out["summary"]["verdicts"]["unsent"] == 36 - attempted
    if fault == "http":
        assert seal["attempts_without_accounting"] == 1
        assert (dest / "provider-error.json").exists()


def test_spending_guard_stops_before_sending(tmp_path, monkeypatch):
    largest = max(Decimal(r["worst_case_usd"]) for r in FROZEN[0]["requests"])
    dest, error, seen = mocked(tmp_path, monkeypatch, allowance=largest)
    assert error is None
    seal = json.loads((dest / "seal.json").read_text())
    assert seal["stop"] == "spending_guard" and seal["requests_attempted"] == len(seen) >= 1
    assert Decimal(seal["accounted_usd"]) <= largest


def test_later_attempts_count_earlier_spend_against_the_cap(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "REPO", tmp_path)
    assert run.destination(1) == tmp_path / "results" / gc.NAME
    assert run.destination(2) == tmp_path / "results" / f"{gc.NAME}-attempt2"
    with pytest.raises(ValueError, match="earlier attempt"):
        run.prior_spend(2)
    first = run.destination(1)
    first.mkdir(parents=True)
    seal = {"accounted_usd": "0.05082", "attempts_without_accounting": 0}
    (first / "seal.json").write_text(json.dumps(seal), encoding="utf-8")
    assert run.prior_spend(1) == 0 and run.prior_spend(2) == Decimal("0.05082")
    monkeypatch.setattr(run, "preflight", lambda auth: FROZEN)
    with pytest.raises(ValueError, match="budget or used destination"):
        run.acquire("d", "mock", gc.CAP, attempt=2, mock=httpx.MockTransport(lambda r: None))
    assert not run.destination(2).exists()
    seal["attempts_without_accounting"] = 1
    (first / "seal.json").write_text(json.dumps(seal), encoding="utf-8")
    with pytest.raises(ValueError, match="earlier attempt"):
        run.prior_spend(2)


def test_wire_guard_refuses_a_changed_body():
    guard = run.Guard()
    guard.pending = {"a": 1}
    with pytest.raises(ValueError, match="wire body mismatch"):
        guard.check(httpx.Request("POST", gc.URL, json={"a": 2}))
    with pytest.raises(ValueError, match="unapproved HTTP"):
        guard.check(httpx.Request("POST", gc.URL, json={"a": 1}))


def test_tampered_ledger_is_refused(tmp_path, monkeypatch):
    dest, error, _ = mocked(tmp_path, monkeypatch)
    path = dest / "002.response"
    path.write_text(path.read_text().replace("0.01", "9.99"))
    with pytest.raises(ValueError, match="ledger integrity"):
        gc.review(dest, frozen=FROZEN)


def test_refusals_before_any_request(tmp_path, monkeypatch):
    with pytest.raises(ValueError, match="external approval"):
        run.preflight("0" * 64)
    monkeypatch.setattr(run, "preflight", lambda auth: FROZEN)
    with pytest.raises(ValueError, match="budget or used destination"):
        run.acquire(
            "d",
            "mock",
            Decimal("0.01"),
            mock=httpx.MockTransport(lambda r: None),
            dest=tmp_path / "x",
            key="k",
        )
    with pytest.raises(ValueError, match="budget or used destination"):
        run.acquire(
            "d",
            "mock",
            gc.CAP + 1,
            mock=httpx.MockTransport(lambda r: None),
            dest=tmp_path / "x",
            key="k",
        )
    with pytest.raises(ValueError, match="mock transport required"):
        run.acquire("d", "mock", gc.CAP, mock=object(), dest=tmp_path / "y", key="k")
    assert not (tmp_path / "x").exists()


def test_frozen_gold_check_matches_sources():
    plan, bodies = run.preflight(run.APPROVAL[0])
    assert digest(plan) == run.APPROVAL[0] and len(bodies) == 36
    assert plan == FROZEN[0] and bodies == FROZEN[1]
