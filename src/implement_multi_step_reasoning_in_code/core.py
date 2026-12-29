"""Deterministic stateful reasoning engine for the troubleshooting scenario."""
from time import monotonic
from .contract import (ReasoningRequest, ReasoningResult, Status, Step, Evidence,
                       ValidationError, EvidenceError)
from .policy import Policy
from .state import ReasoningState
from .evidence import validate_evidence, redact_trace
from .recovery import recovery_action


class ReasoningEngine:
    def __init__(self, policy: Policy | None = None):
        self.policy = policy or Policy()

    def run(self, request: ReasoningRequest, *, now: int = 100) -> ReasoningResult:
        started = monotonic()
        self.policy.authorize(request)
        if not request.correlation_id.strip():
            raise ValidationError("Correlation id is required")
        if len(request.steps) > self.policy.max_steps:
            from .contract import BudgetExceeded
            raise BudgetExceeded("Step budget exceeded")
        ids = [step.step_id for step in request.steps]
        if len(ids) != len(set(ids)):
            raise ValidationError("Step ids must be unique")
        known = set(ids)
        for step in request.steps:
            step.validate()
            if not set(step.requires) <= known:
                raise ValidationError(f"Unknown dependency in {step.step_id}")

        state = ReasoningState(request.correlation_id)
        state.check_version(request.state_version)
        trace: list[dict] = []
        tool_calls = 0
        output_chars = 0
        status = Status.COMPLETE
        failed_step = None

        for step in request.steps:
            if monotonic() - started > self.policy.timeout_seconds:
                status, failed_step = Status.TIMED_OUT, step.step_id
                break
            missing = sorted(set(step.requires) - state.verified)
            if missing:
                status, failed_step = Status.BLOCKED, step.step_id
                trace.append({"step_id": step.step_id, "status": "blocked",
                              "evidence_ids": [], "decision": "missing_dependencies",
                              "missing_dependencies": missing})
                break
            state.begin_step(step.step_id)
            try:
                validate_evidence(step, now=now)
            except EvidenceError:
                status, failed_step = Status.UNVERIFIED, step.step_id
                trace.append({"step_id": step.step_id, "status": "unverified",
                              "evidence_ids": [e.evidence_id for e in step.evidence],
                              "decision": "independent_evidence_required"})
                break
            tool_calls += 1
            output_chars += len(step.claim)
            self.policy.check_budget(len(trace) + 1, tool_calls, output_chars, tool_calls)
            state.verify(step.step_id)
            trace.append({"step_id": step.step_id, "status": "verified",
                          "claim": step.claim,
                          "evidence_ids": [e.evidence_id for e in step.evidence],
                          "decision": "verified_from_independent_evidence"})
        state.status = status
        safe_trace = redact_trace(trace)
        result = ReasoningResult(
            correlation_id=request.correlation_id, status=status, trace=safe_trace,
            verified=sorted(state.verified), failed_step=failed_step,
            next_action=recovery_action(status),
            metrics={"steps_seen": len(trace), "verified_steps": len(state.verified),
                     "tool_calls": tool_calls, "cost_units": tool_calls,
                     "elapsed_ms": round((monotonic() - started) * 1000, 3),
                     "output_chars": output_chars, "state_version": state.version})
        return result


def run_troubleshooting() -> tuple[ReasoningResult, ReasoningResult]:
    """Normal and unresolved sample paths using synthetic evidence only."""
    e1 = Evidence("E-SYM-01", "synthetic_sensor", "Power indicator is off", True, 98)
    e2 = Evidence("E-HYP-01", "synthetic_test", "Outlet voltage measured within range", True, 99)
    e3 = Evidence("E-CHK-01", "synthetic_check", "Device power cable is disconnected", True, 100)
    steps = (
        Step("symptom", "Power indicator is off", (), (e1,), "inspect"),
        Step("hypothesis", "Power supply is available", ("symptom",), (e2,), "test"),
        Step("check", "Cable connection is the likely cause", ("hypothesis",), (e3,), "check"),
        Step("recommendation", "Reconnect cable and recheck indicator", ("check",),
             (Evidence("E-REC-01", "synthetic_observation", "Cable visibly disconnected", True, 100),),
             "recommend"),
    )
    normal = ReasoningEngine().run(ReasoningRequest("corr-normal-001", steps))
    unresolved_steps = (
        Step("symptom", "Power indicator is off", (), (e1,)),
        Step("hypothesis", "Power supply may be unavailable", ("symptom",), ()),
        Step("recommendation", "Replace power supply", ("hypothesis",), (e3,)),
    )
    unresolved = ReasoningEngine().run(ReasoningRequest("corr-unresolved-001", unresolved_steps))
    return normal, unresolved
