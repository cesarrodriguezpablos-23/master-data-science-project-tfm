# SmartRecruit AI - Monitoring Report

- Run ID: `44adb759da594ab089db5be5f16b9b9c`
- Generated at UTC: 2026-12-10T00:45:49.519951+00:00
- Schema version: 1.0.0
- Synthetic operational data: True

## Executive summary

- Global status: **CRITICAL**
- Operational status: **CRITICAL**
- Total alerts: 8
- Critical alerts: 5
- Warning alerts: 3
- Data complete: True
- Deployment decision: **NO-GO**

## Operational monitoring

Metrics represent provider attempts, not user requests.

| Metric | Value |
|---|---:|
| Total attempts | 100 |
| Successful attempts | 80 |
| Failed attempts | 20 |
| Error rate | 20.00% |
| Retry rate | 15.00% |
| Fallback rate | 30.00% |
| Latency P95 | 48025.00 ms |
| Invalid records | 0 |
| Files read | 1 |

## Historical data drift

Historical replay is not live production monitoring.

- Experiment: B
- Gold rows: 5150

| Comparison | Drifted features | Drift share | Status |
|---|---:|---:|---|
| train_vs_validation | 4/8 | 50.00% | critical |
| train_vs_test | 5/8 | 62.50% | critical |

## Alerts

| Severity | Scope | Code | Observed value |
|---|---|---|---:|
| critical | provider_attempts | LLM_ERROR_RATE | 20.0000 percent |
| critical | provider_attempts | LLM_LATENCY_P95 | 48025.0000 milliseconds |
| critical | train_vs_test | FEATURE_DRIFT | 0.6250 proportion |
| critical | train_vs_validation | FEATURE_DRIFT | 0.5000 proportion |
| critical | train_vs_validation | TARGET_PREVALENCE_SHIFT | 0.2181 proportion |
| warning | provider_attempts | LLM_FALLBACK_RATE | 30.0000 percent |
| warning | provider_attempts | LLM_RETRY_RATE | 15.0000 percent |
| warning | train_vs_test | TARGET_PREVALENCE_SHIFT | 0.1957 proportion |

## Governance

- Deployment approved: False
- Deployment decision: NO-GO
- Automatic retraining allowed: False
- Automatic promotion allowed: False
- Human review required: True
- Raw data included: False
- Individual predictions included: False

## Limitations

- Historical alerts are not live incidents.
- Thresholds are initial engineering policies.
- Operational metrics cover retained log files only.
- Concurrent log rotation may affect completeness.
- Target prevalence change does not establish concept drift.
- Monitoring does not authorize hiring decisions.
