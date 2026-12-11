# Block 07 - CI/CD and Security Maturity

## Objective

Strengthen continuous integration, reproducibility,
automated testing and repository security.

## Implemented controls

- GitHub Actions pinned to immutable commit references.
- Checkout credential persistence disabled.
- Dependabot configuration.
- CODEOWNERS configuration.
- Isolated dependency auditing with pip-audit.
- Secret detection with detect-secrets.
- Approved baseline integrity verification.
- Pre-commit quality and security hooks.
- YAML syntax validation.
- Synthetic training smoke tests.
- MLflow training and artifact validation.
- Subprocess coverage measurement.
- Dedicated Docker testing image.
- Minimum statement coverage increased from 51% to 63%.
- Python base image pinned by digest.
- Python 3.12.16 and Debian 13 container runtime.
- Operating system package updates.
- Global and virtual environment pip pinned to 26.3.1.
- Non-root container execution preserved.

## Regression results

| Environment | Passed | Skipped | Failed | Coverage |
|---|---:|---:|---:|---:|
| Windows | 1273 | 1 | 0 | 64.71% |
| Docker Linux | 1271 | 3 | 0 | 63.98% |

Both environments passed the 63% coverage gate.
The independent suite contains 34 test files.

## Docker security results

| Severity | Original | Final |
|---|---:|---:|
| Critical | 9 | 0 |
| High | 69 | 2 |
| Medium | 72 | 2 |
| Low | 64 | 28 |
| Unclassified | 7 | 0 |
| Total | 221 | 32 |

Total reported vulnerability reduction: 85.52%.

## Repository security

- New potential secrets detected: 0.
- Google API key matches: 0.
- Forbidden repository files: 0.
- Approved baseline integrity: PASS.
- Ruff validation: PASS.
- Dependency consistency: PASS.
- YAML syntax validation: PASS.

## Scientific integrity

The protected MLflow database remained unchanged.
Historical scientific metrics and figures were preserved.
No production model promotion was performed.

## Limitations and residual risks

- Docker Scout reports 32 residual vulnerabilities.
- Two high-severity findings remain.
- The reported setuptools component location was not confirmed.
- The bundled ensurepip wheel remains present.
- Three Docker Scout policies remain unmet.
- Vulnerability scans are point-in-time assessments.
- APT package versions are not fully locked.
- Coverage does not establish complete functional correctness.
- Secret scanning does not cover the complete Git history.
- Credential rotation has not been independently verified.
- CODEOWNERS review enforcement has not been verified.
- Dependabot activation on the default branch remains unverified.
- Remote CI execution is pending.

## Governance

The academic NO-GO decision remains unchanged.
The system is not approved for automated hiring or
production deployment.

## Evidence

See final_validation.json and the dependency audit,
secret detection and training smoke evidence directories.

Local validation completed successfully.
Remote GitHub Actions validation remains pending.
