# SmartRecruit AI - Monitoring and Data Drift

## 1. Objective

This MLOps extension introduces operational observability,
historical data drift detection, configurable alerts and
reproducible monitoring reports.

The original academic model, evaluation metrics and
deployment decision remain unchanged.

## 2. Architecture

The monitoring subsystem contains six main modules:

| Module | Responsibility |
|---|---|
| event_store.py | Structured logging, sanitization and rotation |
| operational_metrics.py | Aggregated provider-attempt metrics |
| drift.py | Numerical and categorical drift detection |
| historical_drift.py | Reproduction of original temporal partitions |
| alerts.py | Configurable warning and critical alert policies |
| pipeline.py | Integrated execution and atomic report publication |

Operational monitoring is connected to the shared LLM client.

No prompts, CV contents, candidate identifiers or individual
predictions are intentionally persisted by the monitoring layer.

## 3. Operational observability

The monitoring subsystem calculates:

- Provider attempts and successful attempts.
- Failed attempts and error rates.
- Retry and fallback rates.
- Latency mean, minimum, maximum, P50, P95 and P99.
- Aggregated metrics by operation and model.
- Invalid record counts.
- Monitoring period and retained log coverage.

Metrics represent provider attempts rather than user requests.

The logging system uses rotating JSONL files with an allowlist
of permitted fields and categorical values.

The maximum configured size is 5 MiB per file, with three
rotated backups.

## 4. Historical data drift

The original Experiment B temporal partitions were reproduced
and checked against the original split summary.

| Partition | Applications |
|---|---:|
| Training | 2280 |
| Validation | 1339 |
| Test | 860 |
| Excluded by temporal cutoffs | 671 |
| Total Gold dataset | 5150 |

Numerical drift uses the two-sample Kolmogorov-Smirnov test,
an effect-size threshold and Bonferroni correction.

Categorical drift uses total variation distance.

Missingness and target prevalence changes are also monitored.

### Historical results

| Comparison | Drifted features | Drift share |
|---|---:|---:|
| Training vs validation | 4/8 | 50.00% |
| Training vs test | 5/8 | 62.50% |

| Partition | Positive target prevalence |
|---|---:|
| Training | 27.94% |
| Validation | 6.12% |
| Test | 8.37% |

These results indicate substantial historical distribution
changes. They do not independently establish concept drift
or causal relationships.

## 5. Alert policies

| Metric | Warning | Critical |
|---|---:|---:|
| Provider error rate | 5% | 15% |
| Latency P95 | 15000 ms | 45000 ms |
| Retry rate | 10% | 30% |
| Fallback rate | 20% | 50% |
| Feature drift share | 25% | 50% |
| Absolute target prevalence shift | 10 pp | 20 pp |

Operational alert evaluation requires at least 20 attempts.

These thresholds are initial engineering policies, not
production-calibrated service-level objectives.

## 6. Docker experimental validation

Run ID: 44adb759da594ab089db5be5f16b9b9c

The experiment used 100 synthetic operational events and
the original historical Gold dataset.

No live Gemini calls were required for this experiment.

| Metric | Result |
|---|---:|
| Synthetic attempts | 100 |
| Successful attempts | 80 |
| Failed attempts | 20 |
| Error rate | 20% |
| Retry rate | 15% |
| Fallback rate | 30% |
| Latency P95 | 48025 ms |
| Invalid records | 0 |
| Critical alerts | 5 |
| Warning alerts | 3 |
| Generated reports | 4 |

The container was recreated successfully.

SHA256 verification confirmed that the synthetic log and
all four generated reports remained unchanged.

The container runs as non-root UID 10001.

## 7. Automated validation

| Environment | Passed tests |
|---|---:|
| Windows complete suite | 425 |
| Docker complete suite | 425 |
| Windows independent suite | 395 |
| Clean Docker independent suite | 395 |
| Monitoring-specific tests | 237 |

The independent suite does not require the original Gold
dataset, trained model, MLflow database or Gemini credentials.

Thirty project tests requiring original artifacts remain
part of the complete local validation suite.

### Monitoring coverage

| Module | Coverage |
|---|---:|
| event_store.py | 97% |
| operational_metrics.py | 100% |
| drift.py | 100% |
| historical_drift.py | 98% |
| alerts.py | 100% |
| pipeline.py | 97% |

Overall independent-suite coverage: 48% (rounded).

Ruff, Python compilation and Git whitespace checks passed.

Two non-blocking dependency deprecation warnings remain.

GitHub Actions has been updated. Remote execution of this
extension is pending at the time of this document.

## 8. Reproduction

Run monitoring locally:

    python -m src.monitoring.pipeline

Run monitoring inside Docker:

    docker compose exec -T smartrecruit python -m src.monitoring.pipeline

Run monitoring with synthetic operational data:

    python -m src.monitoring.pipeline --log PATH --synthetic

Run the complete test suite:

    python -m pytest -q

Monitoring reports are published under:

    reports/monitoring/<run_id>/

Each completed execution generates:

- operational_metrics.json
- historical_drift.json
- alerts.json
- monitoring_summary.md

Runtime logs and generated reports are excluded from Git
and Docker build contexts.

Selected aggregate validation reports are preserved in
the evidence directory.

## 9. Governance

The academic model retains its original NO-GO decision.

- Deployment approved: false.
- Automatic retraining allowed: false.
- Automatic promotion allowed: false.
- Human review required: true.

Monitoring does not authorize real recruitment decisions.

The original TFM submission is preserved through the
v2.0-tfm-final Git tag and the unchanged main branch.

## 10. Limitations

- Operational validation uses synthetic events.
- Historical drift alerts are not live production incidents.
- No production load or service-level evaluation was performed.
- Statistical tests may be affected by correlated applications.
- Target prevalence changes do not establish concept drift.
- Concurrent log rotation may affect report completeness.
- Synthetic provenance depends on correct operator labeling.
- Logging rotation is designed for a single process.
- Alerts are generated as reports, not external notifications.
- Monitoring execution is currently initiated manually.
- No automatic retraining or production promotion is enabled.
