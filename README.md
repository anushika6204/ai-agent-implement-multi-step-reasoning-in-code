# Implement Multi-Step Reasoning in Code

A deterministic Python 3.11+ implementation of stateful reasoning across dependent steps. It models a troubleshooting agent that evaluates a symptom, tests a hypothesis, checks the result, and recommends a next action **only after every dependency is independently verified**.

This is a focused assessment implementation. It uses synthetic evidence and no live model, external tool, credential, production data, or consequential action.

## Setup

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
```

If PowerShell blocks activation, use `Set-ExecutionPolicy -Scope Process Bypass` in that terminal and activate again.

## Run

```powershell
python -m pip install -e .
python examples/run_demo.py
```

## Tests

```powershell
python -m pytest
```

The tests cover contract validation, successful dependent reasoning, unresolved evidence, authorization, malformed dependency, stale state/evidence, duplicate/replay protection, budget enforcement, privacy redaction, no self-confirmation, and explicit recovery.

## Project map

- `contract.py`: typed requests, steps, evidence, statuses, and rejection errors.
- `policy.py`: application-level role/scope checks and bounded budgets.
- `state.py`: versioned state, verified set, and replay guard.
- `core.py`: deterministic evidence-gated reasoning loop and troubleshooting fixture.
- `evidence.py`: evidence freshness/independence validation and allowlisted trace redaction.
- `recovery.py`: explicit safe next action for every terminal status.
- `examples/`: valid JSON fixture and runnable demo.
- `tests/`: contract, primary, boundary, and recovery tests.
- `traces/`, `reports/`, `evidence/`: redacted example outputs, test matrix, and defect record.

## Contract and invariants

1. A step can be verified only when all declared dependencies are already verified.
2. A generated claim, model output, plan, or prior response is not independent evidence.
3. A recommendation step is treated like any other dependent step; it cannot run when a premise is unresolved.
4. State version must match the request version; repeated step IDs are rejected.
5. Authorization and budgets are checked in application code, not entrusted to prompts.
6. Trace output contains identifiers and decisions, not raw claims or user context.

The trust boundary is `ReasoningEngine.run` plus `Policy.authorize`, `Step.validate`, and `validate_evidence`. The engine rejects unauthorized requests, unknown dependencies, malformed fields, stale evidence, and generated-only evidence before accepting a step as verified.

## State/status semantics

`complete` means all supplied steps were verified. `blocked` means a dependency is not verified. `unverified` means evidence is missing, stale, future-dated, or not independent. `timed_out` means the execution time cap was reached. `failed` and `partial` are explicit contract states available for callers and recovery; the deterministic demo does not manufacture them.

A proposal is a claim awaiting evidence. A verified result is a claim whose evidence passed required-field, independence, and freshness checks. The trace records evidence IDs and the decision; it does not expose private raw context.

## Concept map: failure modes

- Missing dependency → blocked → collect/resolve prerequisite.
- Missing or stale evidence → unverified → obtain independent current evidence.
- Unauthorized role/scope → reject before protected work.
- Malformed/unknown dependency → validation rejection.
- Duplicate/replayed step → replay rejection.
- Over-budget execution → budget rejection.
- Stale state version → reject and require fresh state.
- Timeout → stop; manual bounded retry only.

## Critical review

**Tempting unsafe design:** allow the model's earlier explanation to count as evidence for its next claim. This creates a self-confirming loop: a plausible first error becomes increasingly confident without an independent observation. The implementation rejects evidence marked `independent=False` and tests that boundary.

**Trade-off:** deterministic evidence gating is inspectable and reproducible, but it cannot establish whether an external sensor or human observation is truthful. Source trust, calibration, and real-world authorization remain operational responsibilities.

**Improvement implemented:** an allowlisted trace projection removes raw claim/context fields while retaining step IDs, status, evidence IDs, and decision. The regression test asserts private payload text is absent.

## Safety, privacy, and operational limits

- Synthetic fixtures only; no secrets or personal data.
- Role and scope authorization is enforced in Python.
- Steps, tool calls, cost units, output size, retries, revisions, turns, and timeout are bounded in policy.
- No external side effects are executed. `next_action` is a recommendation for a human/operator, not an automatic command.
- Evidence freshness uses the deterministic `now` argument for reproducible tests.
- The implementation is not a production authorization service, truth oracle, or clinical/industrial decision system.
- A real adapter must authenticate evidence provenance, enforce ownership, use managed secrets, and independently validate any consequential action.

## Evidence

- `traces/normal.json`: successful redacted trace.
- `traces/unresolved.json`: unresolved path and stop decision.
- `reports/test-matrix.md`: coverage map.
- `evidence/defect-record.md`: intentionally failing fixture and observed safe behavior.
- `evidence/measurements.json`: deterministic run counters and measured local elapsed time.

## Walkthrough

Run `python examples/run_demo.py`, inspect the correlation IDs and statuses, then compare the `verified` list and trace. The normal path reaches the recommendation because its prerequisites have independent evidence. The unresolved path stops at the hypothesis; recommendation is absent from verified state. Run `pytest` to reproduce the boundary assertions.

## Recovery

Do not silently continue after rejection. Correct the source input or obtain new independent evidence, create a fresh request/state version, and rerun within the configured budgets. For timeout, stop and request operator review rather than retrying automatically.


## Optional Render hosting adapter

The assessment engine remains a deterministic Python package. `web_app.py` is a minimal standard-library HTTP adapter for hosting its existing synthetic demo; it does not alter the reasoning rules or accept arbitrary user-supplied claims.

- `GET /`: demo landing page.
- `GET /api/demo`: normal and unresolved synthetic run results as JSON.
- `GET /healthz`: health check.

For Render, use a Python web service with build command `pip install .`, start command `python web_app.py`, and health check path `/healthz`. The adapter binds to `0.0.0.0` and the Render-provided `PORT`.
