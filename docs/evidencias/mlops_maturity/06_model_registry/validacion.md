# Block 06 - Model Registry Validation

Project: SmartRecruit AI V2

Branch: feature/mlops-maturity

Validation date: 2026-12-11

## 1. Validation objective

Verify model registry functionality, historical lineage,
scientific promotion policy and controlled synthetic
model lifecycle without altering scientific conclusions.

## 2. Automated test results

| Suite | Passed | Failed | Errors | Skipped | Coverage |
|---|---:|---:|---:|---:|---:|
| Registry | 336 | 0 | 0 | 0 | 100.00% |
| Full project | 1219 | 0 | 0 | 1 | 62.16% |
| Independent project | 1188 | 0 | 0 | 1 | 60.57% |
| Docker registry | 335 | 0 | 0 | 0 | Not measured |

The omitted Windows test is
test_linux_contention_error_mapping.

Its omission is expected because it validates Linux-specific
lock error handling.

## 3. Coverage

- Registry: 402 of 402 statements.
- Full project: 2975 of 4786 statements.
- Independent project: 2899 of 4786 statements.
- Existing minimum coverage threshold: 51 percent.

The full project contains 336 additional passing tests
compared with the preceding Model Serving block.

## 4. Execution times

| Suite | Seconds |
|---|---:|
| Registry | 18.90 |
| Full project | 63.39 |
| Independent project | 60.75 |
| Docker registry | 13.86 |

These are observed execution times, not controlled
performance benchmarks.

## 5. Quality and integrity checks

| Check | Result |
|---|---|
| Ruff global | PASS |
| Dependency consistency | PASS |
| Python compilation | PASS |
| Workflow YAML validation | PASS |
| Registry XML audit | PASS |
| Global XML audit | PASS |
| Independent XML audit | PASS |
| Docker XML audit | PASS |
| Docker artifact isolation | PASS |
| Scientific report integrity | PASS |
| Database stability after recovery | PASS |

The dependency warnings observed during testing concern
SQLAlchemy and Pandas compatibility within MLflow.
They did not prevent successful execution.

## 6. Scientific governance

- Registered metric checks: 16.
- Historical baseline metric checks: 32.
- Scientific criteria satisfied: 2 of 4.
- Academic promotion: REJECTED.
- Production deployment: NO-GO.
- Automatic promotion: disabled.
- Human review: required.

## 7. Evidence inventory

- [Baseline registration](baseline_registration.json)
- [Promotion assessment](promotion_assessment.json)
- [Synthetic lifecycle](lifecycle_validation.json)
- [Registry test results](pytest-registry-final.xml)
- [Registry coverage](coverage-registry-final.xml)
- [Full test results](pytest-full.xml)
- [Full coverage](coverage-full.xml)
- [Independent test results](pytest-independent.xml)
- [Independent coverage](coverage-independent.xml)
- [Docker test results](pytest-docker-registry.xml)
- [Docker validation](docker_validation.json)
- [Lifecycle integration](pytest-lifecycle-integration.xml)
- [Scientific integration](pytest-scientific-integration.xml)
- [Recovery preparation](recovery_preparation.json)
- [Recovery validation](recovery_validation.json)
- [Consolidated summary](validation_summary.json)
- [Evidence integrity manifest](evidence_manifest.json)

## 8. Privacy and reproducibility

Nine substitutions were performed in the published XML
reports to remove local paths or email-like patterns.

Test and coverage summary values were preserved.

The raw Docker inspection, original databases and trained
model artifacts are not included in the published evidence.

Automated privacy checks do not constitute exhaustive
privacy or security certification.

## 9. Final status

Local validation: PASS.

Docker registry validation: PASS.

CI configuration validation: PASS.

Remote CI execution: PENDING.

Scientific deployment decision: NO-GO.
