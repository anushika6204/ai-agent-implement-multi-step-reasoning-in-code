import pytest
from implement_multi_step_reasoning_in_code.contract import Evidence, Step, ReasoningRequest

@pytest.fixture
def evidence():
    return Evidence("E-1", "synthetic_test", "Independent synthetic observation", True, 99)

@pytest.fixture
def valid_request(evidence):
    steps = (Step("a", "Symptom observed", (), (evidence,)),
             Step("b", "Hypothesis supported", ("a",),
                  (Evidence("E-2", "synthetic_check", "Independent check", True, 100),)))
    return ReasoningRequest("corr-test-001", steps)
