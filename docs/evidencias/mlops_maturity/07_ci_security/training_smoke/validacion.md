# Synthetic training smoke test

## Scope

Validation of the four existing SmartRecruit AI
training pipelines using synthetic data.

## Results

- Four models trained and evaluated.
- Four pytest cases passed.
- Zero failures and zero skipped tests.
- 180 training and 60 validation rows per model.
- Eight predictive features.
- Random seed: 42.
- Missing values and unseen categories tested.
- Serialization and prediction parity verified.
- Independent repeated training verified.
- Four isolated MLflow runs completed.
- Twenty parameters and 72 metrics verified.
- Eight MLflow artifacts recovered.
- Zero registered model versions.
- No production promotion.

## Numerical precision

A boundary tolerance of 1e-12 accommodates
negligible floating-point rounding errors.

The original model implementation and metric
values were not modified.

## Evidence

- [Training summary](training_smoke_summary.json)
- [Pytest results](pytest-training-smoke.xml)

## Governance and limitations

The tests use synthetic data exclusively.

Results do not establish predictive validity
for real recruitment decisions.

The scientific artifacts and original MLflow
database remained unchanged during validation.

The smoke test is configured in the Python
and Docker CI jobs. Remote execution remains
pending at the time of this evidence.

No synthetic models or temporary tracking
databases are included in this publication.

Production decision: NO-GO.
