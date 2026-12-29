"""Versioned state with guarded transitions and replay protection."""
from dataclasses import dataclass, field
from .contract import DuplicateStepError, StaleStateError, Status


@dataclass
class ReasoningState:
    correlation_id: str
    version: int = 0
    verified: set[str] = field(default_factory=set)
    seen_steps: set[str] = field(default_factory=set)
    status: Status = Status.PARTIAL

    def check_version(self, expected: int) -> None:
        if expected != self.version:
            raise StaleStateError(f"Expected state version {expected}, current version is {self.version}")

    def begin_step(self, step_id: str) -> None:
        if step_id in self.seen_steps:
            raise DuplicateStepError(f"Step replay rejected: {step_id}")
        self.seen_steps.add(step_id)

    def verify(self, step_id: str) -> None:
        self.verified.add(step_id)
        self.version += 1

    def snapshot(self) -> dict:
        return {"correlation_id": self.correlation_id, "version": self.version,
                "verified": sorted(self.verified), "status": self.status.value}
