# Test matrix

| Requirement | Test | Expected result |
|---|---|---|
| Required fields and malformed boundary | `tests/contract/test_contract.py` | Reject invalid fields |
| Dependent normal path | `test_dependent_steps_complete` | Complete only after prerequisites |
| Explicit unresolved path | `test_unresolved_stops_before_recommendation` | Unverified; recommendation not run |
| Authorization | `test_unauthorized_rejected_before_protected_work` | Reject request |
| Unknown dependency | `test_unknown_dependency_rejected` | Reject malformed graph |
| Stale state | `test_stale_state_rejected` | Reject version mismatch |
| Duplicate/replay | `test_duplicate_step_ids_rejected`, `test_replay_guard_rejects_duplicate_step` | Reject replay |
| Stale evidence | `test_stale_evidence_is_unverified` | Stop as unverified |
| Budget | `test_budget_caps_are_enforced` | Reject over-cap request |
| Privacy | `test_trace_redacts_claim_and_context` | Raw claim omitted |
| No self-confirmation | `test_evidence_cannot_be_self_confirming` | Unverified |
| Recovery | `tests/recovery/test_recovery.py` | Explicit non-executing action |
