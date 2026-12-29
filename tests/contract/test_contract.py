import pytest
from implement_multi_step_reasoning_in_code.contract import Evidence, Step, ValidationError, EvidenceError
from implement_multi_step_reasoning_in_code.evidence import validate_evidence

def test_required_step_fields_rejected():
    with pytest.raises(ValidationError):
        Step("", "claim").validate()
    with pytest.raises(ValidationError):
        Step("id", "").validate()

def test_evidence_required_fields_rejected():
    with pytest.raises(ValidationError):
        Evidence("", "source", "summary").validate()

def test_generated_content_cannot_be_evidence():
    with pytest.raises(EvidenceError):
        validate_evidence(Step("a", "claim", (), (Evidence("E", "model", "model said so", False, 100),)))

def test_self_dependency_rejected():
    with pytest.raises(ValidationError):
        Step("a", "claim", ("a",)).validate()
