# Academic Champion/Challenger registry

## Implementation

- Module: src/academic_aliases.py
- Tests: tests/test_academic_aliases.py
- Registry: isolated SQLite copy.
- Original registry aliases preserved.

## Academic model roles

- Champion: SmartRecruit_AI_DummyBaseline v1.
- Challenger: SmartRecruit_AI_RandomForest v1.
- Academic promotion decision: REJECTED.
- Production deployment decision: NO-GO.
- Automatic promotion: disabled.
- Human review: required.

## Validation results

- Real MLflow alias assignment: PASS.
- Alias resolution: PASS.
- SQLite integrity: PASS.
- Database tables compared: 71.
- Expected alias additions: 2.
- Unexpected logical changes: 0.
- Historical database SHA256 verification: PASS.
- Source registry SHA256 verification in final execution: PASS.
- Reproducible registry creation: PASS.
- Ruff: PASS.
- Python compilation: PASS.
- Automated tests: 11 passed.
- Statement coverage: 39/39 (100.00%).
- Test duration: 5.77 seconds.

## Incident and correction

The initial manual assignment raised an AssertionError
during final verification.

A read-only comparison confirmed that the only logical
differences between the inspected registries were the
two expected alias additions.

The exact cause of the initial assertion was not confirmed.

The final implementation creates the SQLite copy before
initializing the MLflow client and evaluating promotion.

The final execution verified unchanged SHA256 fingerprints
for both protected databases.

## Limitations

The champion designation is exclusively academic.
Neither model is authorized for production deployment.

The copied registry depends on existing MLflow artifacts.
Automated unit tests use a simulated MLflow client.
Failed operations may leave isolated working copies.

Remote CI validation remains pending.
