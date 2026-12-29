"""Evidence validation and privacy-safe trace projection."""
from .contract import EvidenceError, Step, ValidationError


def validate_evidence(step: Step, now: int = 100, max_age: int = 50) -> None:
    if not step.evidence:
        raise EvidenceError(f"Step {step.step_id} has no evidence")
    for item in step.evidence:
        item.validate()
        if not item.independent:
            raise EvidenceError("Generated reasoning cannot be used as independent evidence")
        if item.observed_at > now or now - item.observed_at > max_age:
            raise EvidenceError(f"Evidence {item.evidence_id} is stale or future-dated")


def redact_trace(trace: list[dict]) -> list[dict]:
    """Allowlisted projection: do not emit raw context, credentials, or personal data."""
    safe = []
    for item in trace:
        safe.append({
            "step_id": item.get("step_id"),
            "status": item.get("status"),
            "evidence_ids": list(item.get("evidence_ids", [])),
            "decision": item.get("decision"),
        })
    return safe
