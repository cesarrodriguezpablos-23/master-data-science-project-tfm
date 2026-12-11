# Block 04 - Reproducible Exploratory Data Analysis

## 1. Identification

- Project: SmartRecruit AI V2.
- Validation date: 2026-12-10.
- Development branch: feature/mlops-maturity.
- Environment: Windows, Python 3.12.10.
- Local validation: PASS.

## 2. Objective

Provide an executed Jupyter notebook that reproduces
the original exploratory analysis and temporal
partitioning of the SmartRecruit AI V2 project.

The notebook complements the original academic
deliverables without modifying their scientific results.

## 3. Deliverables

- [Executed EDA notebook](../../../../notebooks/01_smartrecruit_eda.ipynb)
- [Machine-readable validation evidence](eda_validation.json)

## 4. Notebook structure

The notebook contains 19 analytical sections,
20 Markdown cells and 16 executable code cells.

It covers dataset provenance, data quality,
development cohort selection, target reconstruction,
class imbalance, temporal evolution, Gold features,
correlations and temporal partition validation.

## 5. Execution results

| Indicator | Result |
|---|---:|
| Total cells | 36 |
| Executed code cells | 16/16 |
| Execution errors | 0 |
| Generated figures | 13 |
| HTML outputs | 20 |
| Text streams | 17 |
| Scientific checks passed | 11/11 |
| Execution time | 6.91 seconds |
| Notebook size | 949314 bytes |

Execution outputs are stored inside the notebook.

## 6. Scientific reproduction

| Scientific verification | Result |
|---|---|
| Development cohort | PASS |
| Target reconstruction | PASS |
| Class distribution | PASS |
| Annual positive rate | PASS |
| Gold schema | PASS |
| Experiment A | PASS |
| Experiment B | PASS |
| Original overlap | PASS |
| Numerical reproduction | PASS |
| Dataset integrity | PASS |
| Overall reproducibility | PASS |

## 7. Temporal partition reproduction

| Partition | Experiment A | Experiment B |
|---|---:|---:|
| Training | 746 | 2280 |
| Validation | 3247 | 1339 |
| Test | 860 | 860 |
| Excluded by cutoff | 297 | 671 |
| Total | 5150 | 5150 |

The original temporal splitting functions are reused.

The test population remains identical across both
experiments.

Candidate and job overlap are documented as
methodological limitations.

## 8. Privacy and security

The automated audit inspected notebook source code,
text outputs, HTML outputs and metadata.

All 13 raster figures passed image integrity checks.

Eight hexadecimal findings were identified as
verified dataset SHA256 prefixes truncated by Pandas
to 46 characters.

The exception was restricted to the verified
dataset inventory output.

- Verified false positives: 8.
- Unresolved automated findings: 0.
- Representative visual rendering: PASS.
- Exhaustive visual review: NOT VERIFIED.

The automated audit does not constitute a
comprehensive privacy or security certification.

## 9. Dataset and scientific integrity

Four original Parquet datasets were verified
against their reference SHA256 checksums.

No functional source files were modified.

No original scientific metrics or figures
were modified.

No model retraining was performed.

The original scientific deployment decision
remains NO-GO for real recruitment use.

## 10. Reproduction instructions

Use Python 3.12 and the project environment.

Install the project dependencies and notebook tools
following the main README and packaging documentation.

Ensure the original Silver and Gold datasets
are available in their documented locations.

Open notebooks/01_smartrecruit_eda.ipynb using
Jupyter or the VS Code Jupyter extension.

Select the project Python environment and execute
all cells from the project root context.

The original dataset license and usage restrictions
remain applicable.

## 11. Limitations

- Execution was validated locally on Windows.
- Original datasets are required for reproduction.
- The notebook does not retrain the predictive model.
- Automated privacy detection is not exhaustive.
- Visual inspection covered a representative sample.
- Jupyter emitted non-blocking ZMQ and TCP warnings.
- Remote CI validation remains pending.
- The standard CI workflow does not independently
  reproduce this dataset-dependent notebook.

## 12. Final local validation

- Notebook execution: PASS.
- Scientific reproduction: PASS.
- Automated privacy audit: PASS.
- Dataset integrity: PASS.
- Functional integrity: PASS.
- Scientific integrity: PASS.

Local block validation: PASS.

## 13. Notebook fingerprint

SHA256: a327b80bc018261d9e1d0ecdeb15309bf8ad23b638cf4b415c31333a795db357

## Notebook maintenance correction

Date: 2026-12-11.

Global Ruff validation detected an unused NumPy import.
Only that import was removed from code cell index 3.

### Integrity and traceability

- Historical execution SHA256: `a327b80bc018261d9e1d0ecdeb15309bf8ad23b638cf4b415c31333a795db357`
- Git baseline SHA256: `d820edcce6b6ea84eb91b44dd724e503e0cef7f0b5836864770f5348d1648821`
- Updated notebook SHA256: `759a00b61df0fbdf82035c9072c7ed9f112d02101c2d53949412e31e050e689d`

The historical execution checksum and the Git baseline
checksum differ. The exact cause has not been confirmed.

An exact structural comparison against the Git baseline
confirmed that the only change was removal of the unused
NumPy import.

All 36 cells, execution outputs, execution counts and
metadata were preserved.

The notebook was not re-executed after this correction.

The original execution evidence is retained.

See [notebook correction evidence](notebook_correction.json).
