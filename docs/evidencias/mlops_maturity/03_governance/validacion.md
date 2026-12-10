# MLOps Maturity - Block 03: Governance

## 1. Objective

Establish explicit software licensing, dataset attribution,
contribution guidelines and security reporting procedures
for SmartRecruit AI V2.

The original academic delivery and scientific results
remain unchanged.

## 2. Validation context

- Branch: feature/mlops-maturity
- Base commit: 9c5ffe9c361cd637bcf9377346a12718a76b3950
- Package version: 2.1.0
- Validation date: 2026-12-10
- Status: Local validation passed.

## 3. Governance deliverables

| Document | Purpose |
|---|---|
| LICENSE | Standard MIT software license |
| NOTICE.md | Attribution and licensing boundaries |
| CONTRIBUTING.md | Development and contribution workflow |
| SECURITY.md | Security reporting and responsible disclosure |
| README.md | Public governance documentation |
| pyproject.toml | Package licensing metadata |
| MANIFEST.in | Distribution document inclusion |

## 4. Dataset provenance

The JTH dataset remains subject to CC BY-NC 4.0.

The official Zenodo REST API returned HTTP 200 for
records 21390581 and 20020466.

Both belong to concept record 20020465.

- Used record: https://doi.org/10.5281/zenodo.21390581
- Earlier record: https://doi.org/10.5281/zenodo.20020466
- Concept DOI: https://doi.org/10.5281/zenodo.20020465

The published MD5 checksums match for the three CSV files
and README.md. The dataset card checksum differs.

The registered dataset creator is Julien Romero.
Scientific publication authorship is documented separately
in NOTICE.md.

The original dataset provenance reference is preserved.
No new dataset download was performed during this review.

## 5. Automated validation

| Metric | Result |
|---|---:|
| Total tests | 630 |
| Passed | 629 |
| Skipped | 1 |
| Failures | 0 |
| Errors | 0 |
| Covered statements | 2156 |
| Total statements | 3964 |
| Coverage | 54.39% |
| Required coverage | 51% |

Ruff, Python compilation and dependency validation passed.

Two non-blocking dependency deprecation warnings were
reported during the test suite.

## 6. Final package validation

The distributions were rebuilt from a curated temporary
source workspace after the final governance review.

| Check | Result |
|---|---|
| Wheel files | 67 |
| Source distribution files | 75 |
| Identical runtime files | 60 |
| Preserved CLI entry points | 5 |
| License metadata | PASS |
| Dependency parity | PASS |
| Unexpected files | 0 |
| Unexpected changes | 0 |

### Wheel

- Filename: smartrecruit_ai-2.1.0-py3-none-any.whl
- Size: 130733 bytes
- SHA256: 02e5542d389d6bfccdf93606b9bed12612f5921a3dc091a203cc4986df510398

### Source distribution

- Filename: smartrecruit_ai-2.1.0.tar.gz
- Size: 134111 bytes
- SHA256: 94039b92148529f91b003e84b933027ef16cd11041d30b477492eb49bc789d6c

## 7. Evidence privacy

Three personal filesystem path references were sanitized
from the XML reports.

XML structure, test results and coverage metrics were
preserved. No matching personal paths remained.

## 8. Scientific integrity

The functional source files and tests were unchanged
during this governance block.

Original scientific metrics and figures were preserved.

The scientific deployment decision remains NO-GO.

Human oversight remains mandatory. Automatic production
model promotion and retraining are not enabled.

## 9. Limitations

- This review does not constitute legal certification.
- Copyright ownership was not independently established.
- The MIT license does not grant rights over restricted
  datasets or third-party resources.
- Zenodo verification compared published metadata rather
  than independently downloading both dataset versions.
- Final packages were not independently reinstalled.
- No package was published to PyPI.
- Post-commit GitHub Actions validation remains pending.
- The academic model is not approved for real recruitment
  decisions.

## 10. Supporting evidence

- [Structured validation](governance_validation.json)
- [Coverage report](coverage-full.xml)
- [Test results](pytest-full.xml)

## 11. Conclusion

Local governance validation: PASS.

Software licensing, contribution guidelines, security
documentation, package metadata and dataset attribution
are explicitly documented.

The original scientific conclusions remain unchanged.
