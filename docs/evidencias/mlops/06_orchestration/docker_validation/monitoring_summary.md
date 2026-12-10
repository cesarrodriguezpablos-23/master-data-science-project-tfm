# SmartRecruit AI - Monitoring Report

- Run ID: `e0f7f046916b469bad310bb6e0130894`
- Generated at UTC: 2026-12-10T01:36:18.346379+00:00
- Schema version: 1.0.0
- Synthetic operational data: False

## Executive summary

- Global status: **CRITICAL**
- Operational status: **CRITICAL**
- Total alerts: 6
- Critical alerts: 5
- Warning alerts: 1
- Data complete: True
- Deployment decision: **NO-GO**

## Operational monitoring

Metrics represent provider attempts, not user requests.

| Metric | Value |
|---|---:|
| Total attempts | 96 |
| Successful attempts | 40 |
| Failed attempts | 56 |
| Error rate | 58.33% |
| Retry rate | 31.25% |
| Fallback rate | 16.67% |
| Latency P95 | 0.10 ms |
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
| critical | provider_attempts | LLM_ERROR_RATE | 58.3333 percent |
| critical | provider_attempts | LLM_RETRY_RATE | 31.2500 percent |
| critical | train_vs_test | FEATURE_DRIFT | 0.6250 proportion |
| critical | train_vs_validation | FEATURE_DRIFT | 0.5000 proportion |
| critical | train_vs_validation | TARGET_PREVALENCE_SHIFT | 0.2181 proportion |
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
