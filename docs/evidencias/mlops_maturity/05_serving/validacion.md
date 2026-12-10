# Block 05 - Model Serving Validation

## Scope

SmartRecruit AI V2 academic model serving.

Development branch: feature/mlops-maturity.

Scientific reference: v2.1-pre-maturity.

## Validation summary

| Control | Result |
|---|---|
| API structure and OpenAPI | PASS |
| Pydantic contracts | PASS |
| Original model SHA256 | PASS |
| Local HTTP execution | PASS |
| Docker HTTP execution | PASS |
| Docker runtime isolation | PASS |
| Independent Docker serving tests | 254 passed |
| Full local tests | 883 passed |
| Independent local tests | 853 passed |
| Full global coverage | 58.69% |
| Independent global coverage | 56.96% |
| Serving statement coverage | 99.29% |
| Minimum independent coverage | 51% |
| Windows benchmark | PASS |
| Docker benchmark | PASS |
| Single/batch parity | PASS |
| Evidence privacy inspection | PASS |
| Original scientific reports | PRESERVED |
| Remote GitHub Actions | PENDING |
| Production deployment | NO-GO |

## Performance

Measured requests: 780.

Processed synthetic records: 10200.

Measured request failures: 0.

| Scenario | Windows p95 ms | Docker p95 ms | Windows records/s | Docker records/s |
|---|---:|---:|---:|---:|
| single | 74.298 | 106.455 | 14.849 | 10.709 |
| batch_10 | 78.539 | 104.590 | 143.878 | 108.165 |
| batch_50 | 75.524 | 110.260 | 714.704 | 531.452 |
| batch_100 | 78.920 | 102.186 | 1438.688 | 1082.923 |
| concurrent_4 | 301.804 | 397.887 | 14.492 | 11.057 |
| concurrent_8 | 583.572 | 768.038 | 14.415 | 10.961 |

## Evidence inventory

- [benchmark_docker_9716f8489cc14db98a09074b56b397f1.json](benchmark_docker_9716f8489cc14db98a09074b56b397f1.json)
- [benchmark_windows_43de64a947b149ac9036a1d2a135cfb6.json](benchmark_windows_43de64a947b149ac9036a1d2a135cfb6.json)
- [ci_local_validation.json](ci_local_validation.json)
- [comparison_windows_docker_9716f8489cc14db98a09074b56b397f1.json](comparison_windows_docker_9716f8489cc14db98a09074b56b397f1.json)
- [coverage-full.xml](coverage-full.xml)
- [coverage-independent.xml](coverage-independent.xml)
- [evidence_privacy_validation.json](evidence_privacy_validation.json)
- [metrics_docker_9716f8489cc14db98a09074b56b397f1.json](metrics_docker_9716f8489cc14db98a09074b56b397f1.json)
- [metrics_windows_43de64a947b149ac9036a1d2a135cfb6.json](metrics_windows_43de64a947b149ac9036a1d2a135cfb6.json)
- [pytest-full.xml](pytest-full.xml)
- [pytest-independent.xml](pytest-independent.xml)


## Privacy and scientific integrity

The ten original evidence files were checked against
their recorded SHA256 digests.

Six personal path occurrences and two email-like
patterns were removed from the XML evidence.

Test results and execution times were preserved.

The original trained model and scientific reports
remain unchanged.

## Technical documentation

[Academic model serving](../../../mlops/model_serving.md)

## Limitations

This report documents controlled academic validation.
It is not a production capacity or security certification.

The privacy inspection is pattern-based.
Remote CI remains pending until the development branch
is committed and pushed.

Scientific deployment decision: **NO-GO**.
