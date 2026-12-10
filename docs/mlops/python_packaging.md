# SmartRecruit AI V2 - Python Packaging

## 1. Objective

Provide an installable Python distribution of SmartRecruit AI V2,
separating application code from scientific data, trained models,
credentials and operational resources.

The original academic results remain unchanged.

## 2. Package metadata

| Property | Value |
|---|---|
| Distribution | smartrecruit-ai |
| Version | 2.1.0 |
| Python | >=3.12,<3.13 |
| Build backend | setuptools |
| Formats | Wheel and Source Distribution |
| Deployment decision | NO-GO |

## 3. Build instructions

From the repository root using Python 3.12:

```powershell
python -m pip install setuptools==84.2.1 wheel==0.48.0 build==1.6.1
python -m build --no-isolation
```

The validated distributions were built from an isolated,
allowlisted source context. Direct repository builds must
also be audited before distribution.

## 4. Local installation

Create a dedicated virtual environment:

```powershell
python -m venv .venv-package
.venv-package/Scripts/python.exe -m pip install --constraint requirements-lock.txt dist/smartrecruit_ai-2.1.0-py3-none-any.whl
.venv-package/Scripts/python.exe -m pip check
```

Adjust the Wheel path to its actual build location.

## 5. Workspace configuration

Configure an existing absolute workspace:

```powershell
$env:SMARTRECRUIT_HOME = "C:/SmartRecruit-Workspace"
```

The workspace must contain the scientific resources required
by the selected operation.

Application CSS is loaded from the installed package.
Operational outputs and recruitment databases are written
to the configured workspace.

Datasets, trained models, credentials and recruitment
databases are excluded from the Python distribution.

## 6. Console entry points

| Command | Purpose |
|---|---|
| smartrecruit | Launch Streamlit dashboard |
| smartrecruit-drift | Historical data drift analysis |
| smartrecruit-monitor | Operational monitoring |
| smartrecruit-pipeline | Governed MLOps orchestration |
| smartrecruit-registry | Academic model registration |

Example commands:

```powershell
smartrecruit --port 8510 --headless
smartrecruit-drift --module-help
smartrecruit-monitor
smartrecruit-pipeline
smartrecruit-registry --module-help
```

Activate the package environment before running these commands.

Model registration requires explicit authorization through
the --register argument. This is not production promotion.

## 7. Distribution security

- Explicit package content allowlist.
- SHA256 fingerprints for both distributions.
- Source code and CSS parity verification.
- Exclusion of datasets, models and credentials.
- Secret pattern scanning.
- Independent virtual environment validation.
- External workspace configuration.
- Python safe-path configuration for child processes.
- Local path sanitization in XML evidence.

These controls do not constitute a comprehensive security audit.

## 8. Functional validation

The installed Wheel was validated outside the source repository.

- Five console commands installed successfully.
- Historical drift analysis completed.
- Operational monitoring completed.
- MLOps orchestration completed.
- Registry authorization guard verified.
- Streamlit HTTP health check returned 200.
- Nine scientific reports loaded.
- Seven navigation options detected.
- Zero exceptions during initial dashboard execution.
- Twenty-six scientific resources preserved.

## 9. Automated testing

| Metric | Full suite | Independent suite |
|---|---:|---:|
| Test cases | 630 | 600 |
| Passed | 629 | 599 |
| Skipped | 1 | 1 |
| Failures | 0 | 0 |
| Coverage | 54.39% | 52.47% |

Both local Windows suites exceeded the mandatory
51% coverage threshold.

The CLI and workspace resolution modules achieved
100% statement coverage.

## 10. Governance and limitations

- The scientific deployment decision remains NO-GO.
- No automatic retraining or production promotion.
- No new live Gemini requests were performed.
- Registry protection was tested without new registration.
- Dashboard startup was tested, not every user interaction.
- Monitoring did not use live production traffic.
- Source Distribution was built and audited but not independently installed.
- Linux CI validation remains pending.
- Package publication and distribution licensing remain pending.

## 11. Evidence

See the [packaging validation evidence](../evidencias/mlops_maturity/02_packaging/packaging_validation.json).

The evidence directory contains package fingerprints,
test reports and functional validation reports.

Local Windows user paths were sanitized in the XML reports
before publication.
