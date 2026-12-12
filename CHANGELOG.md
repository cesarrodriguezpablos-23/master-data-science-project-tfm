# Changelog

All notable changes to SmartRecruit AI are documented here.

## [2.3.0] - 2026-12-12

### Added

- Documentary evidence classification.
- Requirement-level CV page navigation and extracted text inspection.
- Explicit visibility of requirements pending human verification.
- Separate documentary and contextualized coverage metrics.
- Synthetic CV benchmark with six development documents.
- Additional holdout evaluation with four synthetic documents.
- Reproducible evaluation scripts and reference annotations.
- Historical extractor snapshots and experimental metrics.
- Documentary evidence regression tests.
- Standalone public dashboard through the Python CLI.
- Bundled aggregate research reports and figures.
- Independent public workspace for demonstration data.
- Graceful CLI shutdown and regression tests.

### Improved

- Contextual evidence retrieval.
- Controlled technical terminology and alias matching.
- Handling of explicit negations and ambiguous mentions.
- Candidate comparison and executive summaries.
- Personalized interview generation.
- Candidate PDF reports.
- Documentary traceability and human oversight.

### Validation

- 1,449 local tests passed before the final lint correction.
- 116 targeted tests passed after the correction.
- 1,451 tests passed after public distribution improvements.
- 150 targeted distribution and recruitment tests passed.
- All 24 bundled research assets match the original SHA256 hashes.
- Seven public dashboard sections visually validated.
- Ruff and repository security checks passed.
- GitHub Actions Quality Gate #33 passed.
- Docker build and runtime validation passed.
- Development benchmark F1-score: 100%.
- Additional synthetic holdout F1-score: 95.83%.

### Limitations

- Two false positives remain in the synthetic holdout.
- Synthetic results do not establish real-world generalization.
- Independent human review of reference annotations is not confirmed.
- Documentary evidence does not independently verify professional skills.
- Automated hiring decisions are not authorized.
- Scientific production deployment remains NO-GO.

### Compatibility

- Existing MLOps infrastructure preserved.
- Existing scientific models and datasets preserved.
- Documentary coverage threshold of 70% preserved.
- Python 3.12 compatibility maintained.

## [2.2.0] - 2026-12-12

- Advanced MLOps and LLMOps maturity.
- Public distribution through PyPI and Docker Hub.
- Verified Python packaging and container distribution.
- Model registry, monitoring and reproducibility evidence.

## Previous milestones

- v2.1-pre-maturity: baseline before advanced MLOps maturity.
- v2.0-tfm-final: original academic TFM milestone.
