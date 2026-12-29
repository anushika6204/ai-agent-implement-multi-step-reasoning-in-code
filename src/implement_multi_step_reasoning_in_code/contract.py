"""Typed public contracts. Generated claims and independently sourced evidence are distinct."""
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Status(str, Enum):
    COMPLETE = "complete"
    BLOCKED = "blocked"
    UNVERIFIED = "unverified"
    PARTIAL = "partial"
    FAILED = "failed"
    TIMED_OUT = "timed_out"


class ReasoningError(ValueError):
    """Base class for rejected input or unsafe transitions."""


class AuthorizationError(ReasoningError):
    pass


class ValidationError(ReasoningError):
    pass


class StaleStateError(ReasoningError):
    pass


class DuplicateStepError(ReasoningError):
    pass


class BudgetExceeded(ReasoningError):
    pass


class EvidenceError(ReasoningError):
    pass


@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    source: str
    summary: str
    independent: bool = True
    observed_at: int = 0

    def validate(self) -> None:
        if not self.evidence_id.strip() or not self.source.strip() or not self.summary.strip():
            raise ValidationError("Evidence requires id, source, and inspectable summary")
        if self.observed_at < 0:
            raise ValidationError("Evidence timestamp cannot be negative")


@dataclass(frozen=True)
class Step:
    step_id: str
    claim: str
    requires: tuple[str, ...] = ()
    evidence: tuple[Evidence, ...] = ()
    action: str = "inspect"

    def validate(self) -> None:
        if not self.step_id.strip() or not self.claim.strip():
            raise ValidationError("Step id and claim are required")
        if len(set(self.requires)) != len(self.requires):
            raise ValidationError(f"Duplicate dependency in {self.step_id}")
        if self.step_id in self.requires:
            raise ValidationError("A step cannot depend on itself")
        for item in self.evidence:
            item.validate()


@dataclass(frozen=True)
class ReasoningRequest:
    correlation_id: str
    steps: tuple[Step, ...]
    role: str = "operator"
    scope: str = "troubleshooting:read"
    owner: str = "synthetic-user"
    state_version: int = 0


@dataclass
class ReasoningResult:
    correlation_id: str
    status: Status
    trace: list[dict[str, Any]] = field(default_factory=list)
    verified: list[str] = field(default_factory=list)
    failed_step: str | None = None
    next_action: str = "stop_and_review"
    metrics: dict[str, Any] = field(default_factory=dict)
