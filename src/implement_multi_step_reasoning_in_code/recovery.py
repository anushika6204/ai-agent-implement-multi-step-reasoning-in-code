"""Explicit safe recovery decisions; never auto-run a protected action."""
from .contract import Status


def recovery_action(status: Status) -> str:
    return {
        Status.COMPLETE: "present_verified_recommendation",
        Status.BLOCKED: "resolve_missing_dependency_then_retry_with_new_version",
        Status.UNVERIFIED: "collect_independent_evidence",
        Status.PARTIAL: "inspect_last_verified_snapshot",
        Status.FAILED: "operator_review_and_recover",
        Status.TIMED_OUT: "stop_and_retry_manually_within_budget",
    }[status]
