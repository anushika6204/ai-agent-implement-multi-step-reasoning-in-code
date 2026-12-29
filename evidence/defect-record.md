# Defect record: self-confirming evidence

- Fixture: `test_evidence_cannot_be_self_confirming` supplies an evidence record with `independent=False`, sourced from `model_output`.
- Unsafe behavior if defect existed: model-generated content could verify itself and unlock dependent recommendations.
- Expected: the evidence boundary rejects it; engine returns `unverified`; downstream recommendation cannot proceed.
- Reproduction: `python -m pytest tests/boundary/test_boundary.py::test_evidence_cannot_be_self_confirming -q`
- Status: regression test passes against the corrected implementation.
