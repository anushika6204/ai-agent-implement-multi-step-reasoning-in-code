from implement_multi_step_reasoning_in_code.recovery import recovery_action
from implement_multi_step_reasoning_in_code.contract import Status

def test_recovery_is_explicit_and_non_executing():
    assert recovery_action(Status.BLOCKED) == "resolve_missing_dependency_then_retry_with_new_version"
    assert recovery_action(Status.TIMED_OUT) == "stop_and_retry_manually_within_budget"
    assert recovery_action(Status.UNVERIFIED) == "collect_independent_evidence"
