import pytest
from implement_multi_step_reasoning_in_code.core import ReasoningEngine
from implement_multi_step_reasoning_in_code.contract import (
    ReasoningRequest, Step, Evidence, AuthorizationError, ValidationError,
    StaleStateError, EvidenceError, BudgetExceeded, Status
)
from implement_multi_step_reasoning_in_code.policy import Policy
from implement_multi_step_reasoning_in_code.state import ReasoningState
from implement_multi_step_reasoning_in_code.evidence import redact_trace

def test_unauthorized_rejected_before_protected_work(valid_request):
    request = ReasoningRequest(valid_request.correlation_id, valid_request.steps,
                               role="guest")
    with pytest.raises(AuthorizationError):
        ReasoningEngine().run(request)

def test_unknown_dependency_rejected(valid_request):
    bad = ReasoningRequest("corr-bad", (Step("x", "claim", ("missing",),
                              (Evidence("E", "src", "summary"),)),))
    with pytest.raises(ValidationError):
        ReasoningEngine().run(bad)

def test_stale_state_rejected(valid_request):
    request = ReasoningRequest(valid_request.correlation_id, valid_request.steps,
                               state_version=2)
    with pytest.raises(StaleStateError):
        ReasoningEngine().run(request)

def test_duplicate_step_ids_rejected(valid_request):
    step = valid_request.steps[0]
    bad = ReasoningRequest("corr-dup", (step, step))
    with pytest.raises(ValidationError):
        ReasoningEngine().run(bad)

def test_replay_guard_rejects_duplicate_step():
    state = ReasoningState("corr")
    state.begin_step("one")
    with pytest.raises(Exception):
        state.begin_step("one")

def test_stale_evidence_is_unverified():
    request = ReasoningRequest("corr-stale", (
        Step("a", "old claim", (), (Evidence("E-old", "sensor", "old", True, 1),)),
    ))
    result = ReasoningEngine().run(request, now=100)
    assert result.status is Status.UNVERIFIED

def test_budget_caps_are_enforced():
    engine = ReasoningEngine(Policy(max_steps=1))
    with pytest.raises(BudgetExceeded):
        engine.run(ReasoningRequest("corr-budget", (
            Step("a", "one", (), (Evidence("E1","src","one"),)),
            Step("b", "two", (), (Evidence("E2","src","two"),)),
        )))

def test_trace_redacts_claim_and_context():
    raw = [{"step_id":"a","status":"verified","claim":"private payload",
            "evidence_ids":["E1"],"decision":"verified_from_independent_evidence"}]
    safe = redact_trace(raw)
    assert "claim" not in safe[0]
    assert "private payload" not in str(safe)

def test_evidence_cannot_be_self_confirming():
    request = ReasoningRequest("corr-self", (
        Step("a", "model generated conclusion", (),
             (Evidence("E-model", "model_output", "same conclusion", False),)),
    ))
    result = ReasoningEngine().run(request)
    assert result.status is Status.UNVERIFIED
