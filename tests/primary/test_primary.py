from implement_multi_step_reasoning_in_code.core import ReasoningEngine, run_troubleshooting
from implement_multi_step_reasoning_in_code.contract import Status

def test_dependent_steps_complete(valid_request):
    result = ReasoningEngine().run(valid_request)
    assert result.status is Status.COMPLETE
    assert result.verified == ["a", "b"]
    assert result.correlation_id == "corr-test-001"

def test_unresolved_stops_before_recommendation():
    _, result = run_troubleshooting()
    assert result.status is Status.UNVERIFIED
    assert result.failed_step == "hypothesis"
    assert "recommendation" not in result.verified
    assert result.next_action == "collect_independent_evidence"

def test_normal_scenario_reaches_recommendation():
    result, _ = run_troubleshooting()
    assert result.status is Status.COMPLETE
    assert "recommendation" in result.verified
