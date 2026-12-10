# Contributing to SmartRecruit AI V2

Thank you for your interest in contributing to SmartRecruit AI V2.

This project follows reproducible engineering, responsible AI,
data governance, MLOps and LLMOps practices.

## 1. Development principles

- Preserve reproducibility and scientific integrity.
- Maintain clear separation between code, data and models.
- Protect personal information and credentials.
- Document technical decisions and limitations.
- Prioritize maintainability and automated testing.
- Preserve human oversight in recruitment workflows.

## 2. Development environment

Requirements:

- Python 3.12.
- Git.
- Docker for container validation.
- A dedicated Python virtual environment.

Create the development environment:

```powershell
python -m venv .venv
.venv/Scripts/Activate.ps1
python -m pip install -r requirements-lock.txt
python -m pip install -r requirements-dev.txt
python -m pip check
```

External API credentials must be configured locally.

Never commit the .env file or authentication credentials.

## 3. Git workflow

The main branch preserves the academic project baseline.

Create a dedicated feature branch for each improvement.

```powershell
git checkout main
git pull --ff-only origin main
git checkout -b feature/descriptive-name
```

For ongoing MLOps maturity work, use the designated
feature/mlops-maturity branch as the development baseline.

Use descriptive commits and avoid unrelated changes.

Do not force-push shared branches.

All proposed changes should be reviewed before merging.

## 4. Project organization

| Directory | Responsibility |
|---|---|
| src/ | Data science and application logic |
| app/ | Streamlit user interface |
| tests/ | Automated tests |
| docs/ | Technical and academic documentation |
| reports/ | Scientific and operational reports |
| data/ | Local data workspace |
| models/ | Local trained model artifacts |
| notebooks/ | Exploratory and reproducible analysis |
| scripts/ | Operational automation |

## 5. Code quality

Contributions should:

- Follow the existing project architecture.
- Use clear function and variable names.
- Include appropriate type annotations.
- Document public interfaces.
- Handle errors explicitly.
- Avoid unnecessary dependencies.
- Maintain compatibility with Python 3.12.

Run static validation before committing:

```powershell
python -m ruff check src app tests --select F,E9
python -m compileall -q src app tests
python -m pip check
```

## 6. Automated testing

New functionality must include appropriate automated tests.

Bug fixes should include regression tests where practical.

Run the complete local test suite:

```powershell
python -m pytest tests -q --cov=src --cov=app --cov-report=term-missing --cov-fail-under=51
```

The complete suite requires the local scientific resources.

The independent test suite is defined in:

.github/workflows/quality-gate.yml

The current mandatory coverage threshold is 51 percent.

Coverage must not be reduced simply to make a failing
quality gate pass.

Tests involving external AI services should use controlled
mocks unless explicitly designated as integration tests.

## 7. Continuous integration

GitHub Actions validates:

- Python dependencies.
- Static code quality.
- Independent automated tests.
- Minimum test coverage.
- Docker image construction.
- Container runtime health.
- Container execution with restricted privileges.

A contribution should not be merged while mandatory
quality checks are failing.

## 8. Scientific integrity

The original academic results must remain reproducible.

Do not silently modify:

- Historical data partitions.
- Evaluation metrics.
- Original scientific figures.
- Protected model artifacts.
- Recorded scientific conclusions.

Scientific changes require separate experiments,
documented methodology and explicit review.

The original deployment decision remains NO-GO.

A successful technical quality gate does not imply
scientific approval for production deployment.

## 9. MLOps and model governance

Model-related contributions must document:

- Data provenance.
- Training configuration.
- Evaluation methodology.
- Model version and artifact integrity.
- Comparison against the appropriate baseline.
- Known limitations and deployment risks.

Automatic model promotion and retraining must not bypass
the established scientific quality gate.

Academic model registration does not authorize
production deployment.

## 10. LLMOps and responsible AI

Generative AI contributions must:

- Preserve human supervision.
- Avoid unsupported candidate claims.
- Distinguish extracted evidence from generated content.
- Protect candidate information.
- Handle API failures and timeouts.
- Include deterministic tests where possible.
- Document model and prompt changes.
- Avoid exposing prompts containing personal information.

AI-generated recruitment recommendations must not be
treated as autonomous employment decisions.

## 11. Data protection and licensing

The original software code is licensed under MIT,
subject to the scope described in NOTICE.md.

The JTH dataset is subject to CC BY-NC 4.0 and
its documented restrictions.

Do not commit:

- Raw or restricted datasets.
- Trained model binaries.
- Personal candidate information.
- Recruitment databases.
- API keys or access tokens.
- Local environment files.
- Unreviewed operational logs.

Third-party resources retain their respective rights.

Contributors must have the necessary rights to submit
their contributions under the applicable license.

## 12. Documentation and evidence

Substantial changes should include:

- Technical documentation.
- Reproduction instructions.
- Automated validation results.
- Known limitations.
- Relevant operational evidence.

Evidence must be reviewed for credentials, personal
information and unnecessary local system paths.

## 13. Pull request checklist

- [ ] Changes have a clearly defined purpose.
- [ ] Code follows the existing architecture.
- [ ] Ruff validation passes.
- [ ] Automated tests pass.
- [ ] Coverage threshold is satisfied.
- [ ] Documentation is updated.
- [ ] Scientific integrity is preserved.
- [ ] No credentials or restricted data are included.
- [ ] Licensing obligations are respected.
- [ ] Mandatory CI checks pass.

## 14. Security issues

Security vulnerabilities should be reported privately.

Do not disclose credentials, personal information or
exploitable vulnerability details in public issues.

See SECURITY.md for the project security policy.

## 15. Academic scope

SmartRecruit AI V2 is an academic research project.

Contributions must preserve the distinction between
technical functionality and scientific suitability.

Production recruitment requires independent validation,
appropriate governance and applicable legal compliance.
