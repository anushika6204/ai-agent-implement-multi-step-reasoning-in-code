"""Application-enforced authorization and bounded execution policy."""
from dataclasses import dataclass
from .contract import AuthorizationError, BudgetExceeded, ReasoningRequest


@dataclass(frozen=True)
class Policy:
    allowed_roles: tuple[str, ...] = ("operator", "reviewer")
    required_scope: str = "troubleshooting:read"
    max_steps: int = 8
    max_tool_calls: int = 8
    max_output_chars: int = 6000
    max_cost_units: int = 8
    max_retries: int = 0
    max_plan_revisions: int = 0
    max_turns: int = 1
    timeout_seconds: float = 2.0

    def authorize(self, request: ReasoningRequest) -> None:
        if request.role not in self.allowed_roles or request.scope != self.required_scope:
            raise AuthorizationError("Role or scope is not authorized")
        if not request.owner.strip():
            raise AuthorizationError("Request owner is required")

    def check_budget(self, step_count: int, tool_calls: int, output_chars: int, cost_units: int) -> None:
        if step_count > self.max_steps or tool_calls > self.max_tool_calls:
            raise BudgetExceeded("Step or tool-call budget exceeded")
        if output_chars > self.max_output_chars or cost_units > self.max_cost_units:
            raise BudgetExceeded("Output or cost budget exceeded")
