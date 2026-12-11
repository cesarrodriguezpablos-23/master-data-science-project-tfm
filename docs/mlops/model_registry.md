# Model Registry and Model Lifecycle

## 1. Purpose and scope

SmartRecruit AI V2 implements an academic model registry
based on MLflow to demonstrate model versioning, lineage,
scientific comparison, controlled promotion and rollback.

This extension belongs to the MLOps maturity improvement
branch and preserves the original scientific evaluation.

It does not authorize production deployment or automated
recruitment decisions.

## 2. Architecture

```mermaid
flowchart TD
    A[Historical MLflow experiments] --> B[Isolated registry]
    C[Dummy Baseline artifact] --> B
    D[Random Forest artifact] --> B
    B --> E[Champion Challenger comparison]
    E --> F[Scientific quality gate]
    F --> G[Academic promotion assessment]
    G --> H[Promotion rejected]
    G --> I[Production NO-GO]
    J[Synthetic registry] --> K[Manual promotion]
    K --> L[Prediction verification]
    L --> M[Rollback]
    M --> N[Original predictions restored]
```

The scientific registry and synthetic lifecycle registry
are separated from the original historical tracking database.

The original scientific models are not retrained or replaced
by this extension.

## 3. Implementation components

| Module | Responsibility |
|---|---|
| `src/baseline_registry.py` | Baseline registration and historical lineage |
| `src/champion_challenger.py` | Scientific model comparison |
| `src/promotion_policy.py` | Registry validation and promotion assessment |
| `src/registry_lifecycle.py` | Controlled synthetic version transitions |

### 3.1 Baseline registration

The DummyClassifier baseline is registered retrospectively
using the preserved training and evaluation evidence.

Registration validates:

- Model artifact SHA256.
- Pipeline structure and expected input features.
- Class labels and class prior.
- Historical training and evaluation runs.
- Recorded metric consistency.
- Synthetic prediction parity.
- Model registration metadata and academic alias.

The baseline is registered as:

| Property | Value |
|---|---|
| Registered model | SmartRecruit_AI_DummyBaseline |
| Version | 1 |
| Alias | academic_baseline |
| Status | READY |
| Purpose | Academic research |
| Deployment approved | False |

The registration verifies 32 historical metric values
across the relevant training and evaluation partitions.

### 3.2 Challenger registration

The existing Random Forest model remains available through
its academic registry entry.

| Property | Value |
|---|---|
| Registered model | SmartRecruit_AI_RandomForest |
| Version | 1 |
| Alias | academic_reference |
| Status | READY |
| Purpose | Academic research |
| Deployment approved | False |

READY is an MLflow registration status. It does not imply
scientific approval or operational authorization.

## 4. Scientific Champion/Challenger comparison

The comparison uses the preserved independent temporal
evaluation corresponding to experiment B and test year 2025.

The evaluation contains 860 observations.

| Metric | Baseline | Challenger |
|---|---:|---:|
| Average Precision | 0.083721 | 0.096578 |
| ROC AUC | 0.500000 | 0.545439 |
| Balanced Accuracy | 0.500000 | 0.510470 |
| Accuracy | 0.916279 | 0.831395 |
| Precision | 0.000000 | 0.098901 |
| Recall | 0.000000 | 0.125000 |
| F1 | 0.000000 | 0.110429 |
| Brier Score | 0.114997 | 0.170965 |
| Log Loss | 0.406978 | 0.526633 |

Average Precision improves by approximately 15.36 percent
relative to the baseline.

However, Brier Score deteriorates by approximately
48.67 percent.

The 95 percent bootstrap confidence interval for the
absolute Average Precision improvement is approximately:

[-0.010938, 0.066524]

The interval includes zero.

## 5. Scientific quality gate

| Criterion | Result |
|---|---|
| Average Precision above baseline | PASS |
| Statistically positive improvement | FAIL |
| ROC AUC above random | PASS |
| Brier Score not worse than baseline | FAIL |

Two of four scientific criteria are satisfied.

The resulting decisions are:

- Academic promotion: REJECTED.
- Academic reference recommendation: Dummy Baseline.
- Automatic promotion: disabled.
- Production promotion: prohibited by application policy.
- Deployment decision: NO-GO.
- Human review: required.
- Automated hiring: prohibited by application policy.

The recommendation does not authorize the baseline for
real recruitment decisions.

The existing academic aliases remain unchanged.

## 6. Promotion assessment

The promotion policy validates the isolated registry,
registered model metadata, historical source runs,
artifact checksums and scientific reports.

The scientific integration verifies:

- 16 registered metric values.
- 32 historical baseline metric values.
- 48 metric checks in total.
- Both registered model versions.
- Academic aliases before and after assessment.
- Preservation of the original tracking database.
- Preservation of the isolated comparison registry.
- Preservation of scientific model artifacts and reports.

The assessment is read-only with respect to the evaluated
registry state. No model promotion is executed.

## 7. Controlled model lifecycle

A separate synthetic registry demonstrates the operational
mechanics of version promotion and rollback.

The demonstration uses two synthetic DummyClassifier
versions and the academic_demo alias.

| Stage | Alias version | Synthetic predictions |
|---|---:|---|
| Initial state | 1 | [0, 0] |
| Manual promotion | 2 | [1, 1] |
| Rollback | 1 | [0, 0] |

The demonstration verifies:

- Explicit manual approval requirement.
- Expected current version validation.
- Rejection of stale version transitions.
- Rejection of invalid rollback direction.
- Registered model readiness.
- Academic metadata validation.
- Restoration of the original predictions.
- Traceable promotion and rollback events.

No scientific model alias is changed by the synthetic
lifecycle demonstration.

Manual approval is an application-level control, not an
authenticated production authorization mechanism.

## 8. Testing strategy

| Component | Statements | Covered |
|---|---:|---:|
| Baseline Registry | 138 | 138 |
| Champion/Challenger | 99 | 99 |
| Promotion Policy | 91 | 91 |
| Registry Lifecycle | 74 | 74 |
| Total | 402 | 402 |

The registry suite contains 336 passing tests, including
real MLflow lifecycle and scientific registry integration.

The scientific integration requires the original local
artifacts and is excluded from independent CI suites.

The remaining 335 tests can execute independently of
the original scientific artifacts.

## 9. Reproduction

Run the independent registry suite from the repository root:

```bash
python -m pytest tests/test_baseline_registry.py tests/test_champion_challenger.py tests/test_promotion_policy.py tests/test_registry_lifecycle.py tests/test_registry_lifecycle_integration.py -q
```

When the preserved local scientific registry and model
artifacts are available, also execute:

```bash
python -m pytest tests/test_scientific_registry_integration.py -q
```

The scientific integration references the locally preserved
isolated registry. It is not a registry reconstruction tool.

For the complete local project:

```bash
python -m pytest tests -q --cov=src --cov=app --cov-report=term
```

## 10. Docker and CI/CD

The 335 independent registry tests were executed in an
isolated Linux/AMD64 Docker container.

The container used:

- A non-root user with UID 10001.
- Disabled network access.
- Dropped Linux capabilities.
- No-new-privileges.
- No mounted scientific artifacts.
- No Gemini or Google API credentials.

Both CI jobs include the five new independent test files,
bringing each configured suite to 30 test files.

The existing global coverage threshold remains 51 percent.

Remote execution of the updated workflow is pending
at the time of this documentation.

## 11. Integrity and incident recovery

An unintended MLflow run was created during development
by an incompletely mocked logging operation.

The incident was investigated and recovered through a
validated SQLite recovery copy.

The historical logical records were preserved, but the
original pre-incident byte-level checksum was not restored.

See the dedicated incident recovery report for the
recovery procedure, evidence and limitations.

## 12. Limitations

- Statement coverage is not exhaustive correctness.
- The scientific model does not satisfy all quality criteria.
- The synthetic lifecycle is not a production deployment.
- Application flags are not external access controls.
- Concurrent atomic promotion is not demonstrated.
- Production RBAC and authenticated approval are not implemented.
- Local registry artifacts are not distributed publicly.
- Serialized model artifacts must originate from trusted sources.
- Privacy checks are limited to the defined audit patterns.
- No production recruitment decision is authorized.

## 13. Evidence

- [Validation report](../evidencias/mlops_maturity/06_model_registry/validacion.md)
- [Incident recovery](../evidencias/mlops_maturity/06_model_registry/incident_recovery.md)
- [Validation summary](../evidencias/mlops_maturity/06_model_registry/validation_summary.json)
- [Promotion assessment](../evidencias/mlops_maturity/06_model_registry/promotion_assessment.json)
- [Lifecycle evidence](../evidencias/mlops_maturity/06_model_registry/lifecycle_validation.json)
- [Evidence manifest](../evidencias/mlops_maturity/06_model_registry/evidence_manifest.json)
