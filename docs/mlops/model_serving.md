# Academic Model Serving

## 1. Purpose and scope

SmartRecruit AI V2 provides an independent REST API for
controlled academic evaluation of its original Random Forest
reference model.

The API is intended exclusively for synthetic experiments.
It is not approved for real recruitment, automated hiring,
candidate ranking or production deployment.

Scientific deployment decision: **NO-GO**.

## 2. Architecture

```mermaid
flowchart TD
    A[Synthetic academic client] --> B[FastAPI]
    B --> C[Pydantic validation]
    C --> D[Academic model service]
    D --> E[SHA256 verified reference model]
    E --> F[Academic inference response]
    B --> G[Privacy-preserving telemetry]
    G --> H[JSONL event store]
    H --> I[Operational metrics]
    J[Scientific governance NO-GO] --> D
    J --> F
```

The API is independent from the Streamlit dashboard.
The original scientific pipeline and model remain unchanged.

## 3. Implementation

| Component | Responsibility |
|---|---|
| src/serving/api.py | HTTP endpoints and application lifecycle |
| src/serving/schemas.py | Typed input and output contracts |
| src/serving/model_service.py | Model integrity and inference |
| src/serving/telemetry.py | Structured operational events |
| src/serving/metrics.py | Aggregate operational indicators |
| scripts/benchmark_serving.py | Synthetic performance evaluation |

## 4. API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Service liveness |
| GET | /ready | Model readiness |
| GET | /model/info | Model and governance metadata |
| POST | /predict | Single synthetic inference |
| POST | /predict/batch | Bounded synthetic batch inference |
| GET | /docs | Swagger UI |
| GET | /redoc | ReDoc |
| GET | /openapi.json | Machine-readable API contract |

The service distinguishes liveness from model readiness.
Model unavailability and inference failures are handled
without returning internal exception details.

## 5. Input contract

All eight model features are required as fields.

Seven numerical fields accept non-negative numbers or null.
Contract type accepts freelance or permanent.

| Feature | Type |
|---|---|
| required_skills_count | Nullable number |
| required_hard_skills_count | Nullable number |
| required_programming_count | Nullable number |
| required_tools_count | Nullable number |
| required_experience_years | Nullable number |
| contract_type | Categorical string |
| expertise_count | Nullable number |
| job_age_days | Nullable number |

Additional properties are forbidden.
Batch requests contain between 1 and 100 records.

The schema does not establish whether submitted data is
genuinely synthetic. Operators must enforce this restriction.

## 6. Model integrity

Original artifact:

    models/B_random_forest_tuned.joblib

Expected SHA256:

    a34b785a29fbf41d091685d689a8b917f555400bd3969b53449d5a1ff3abdcd4

The service verifies model integrity before deserialization
and checks the expected pipeline, features and class contract.

Only trusted local artifacts may be loaded.
A matching digest is not a general security certification.

No model retraining or scientific metric modification was
performed during the implementation of this API.

## 7. Scientific governance

Responses include governance metadata:

- purpose: academic_research
- deployment_approved: false
- deployment_decision: NO-GO
- human_review_required: true
- automated_hiring_allowed: false

These restrictions do not constitute an authorization system.
The API must remain within its controlled academic environment.

## 8. Local execution

Run from the repository root with the Python environment
and required dependencies installed.

PowerShell:

```powershell
$env:SMARTRECRUIT_ACADEMIC_INFERENCE = "1"
$env:SMARTRECRUIT_INFERENCE_LOG = "$PWD/logs/serving/inference.jsonl"

python -m uvicorn src.serving.api:app --host 127.0.0.1 --port 8000 --workers 1 --no-access-log
```

Swagger UI:

http://127.0.0.1:8000/docs

Use only synthetic test inputs.

Stop the local server with Ctrl+C.

## 9. Docker execution

The academic API is an optional Docker Compose service.

```powershell
docker compose --profile academic-serving build smartrecruit-api

docker compose --profile academic-serving up -d --no-deps --wait smartrecruit-api

docker compose --profile academic-serving ps smartrecruit-api
```

Stop the API independently:

```powershell
docker compose --profile academic-serving stop smartrecruit-api
```

The original Streamlit service remains separate.

## 10. Container security controls

Validated runtime configuration:

- Non-root user UID and GID 10001.
- Localhost-only published port.
- Read-only root filesystem.
- Read-only reference model mount.
- Dedicated writable telemetry directory.
- All Linux capabilities dropped.
- No-new-privileges enabled.
- No privileged container execution.
- No Gemini or Google API credentials injected.
- Explicit academic activation.
- No automatic container restart.

These controls reduce exposure but do not replace
authentication, authorization or a comprehensive security audit.

## 11. Operational observability

The API records structured HTTP request events without
retaining raw inference inputs or outputs in its telemetry.

Operational metrics include:

- Request counts and HTTP status codes.
- Success and error rates.
- Client and server errors.
- Mean, minimum and maximum latency.
- Latency percentiles p50, p95 and p99.
- Per-endpoint aggregation.
- Invalid, duplicate and unreadable event indicators.

Example local aggregation:

```powershell
python -m src.serving.metrics --log logs/serving/inference.jsonl
```

Windows telemetry contained 407
requests, with 0 errors.

Docker cumulative telemetry contained
425 requests, with
0 errors.

Telemetry counts include operational requests and are
not equivalent to measured benchmark requests.

## 12. Benchmark methodology

One benchmark run was performed per environment.
The server used one worker and repeated synthetic inputs.

The Docker benchmark client ran on Windows.

Scenarios included individual inference, batches of
10, 50 and 100 records, and concurrency levels 4 and 8.

| Metric | Windows | Docker |
|---|---:|---:|
| Measured requests | 390 | 390 |
| Successful requests | 390 | 390 |
| Failed requests | 0 | 0 |
| Processed records | 5100 | 5100 |
| Telemetry write failures | 0 | 0 |
| Single/batch parity | PASS | PASS |

## 13. Performance results

HTTP latency p95 is measured in milliseconds.
Throughput is measured in records per second.

| Scenario | Windows p95 | Docker p95 | Windows records/s | Docker records/s |
|---|---:|---:|---:|---:|
| single | 74.298 | 106.455 | 14.849 | 10.709 |
| batch_10 | 78.539 | 104.590 | 143.878 | 108.165 |
| batch_50 | 75.524 | 110.260 | 714.704 | 531.452 |
| batch_100 | 78.920 | 102.186 | 1438.688 | 1082.923 |
| concurrent_4 | 301.804 | 397.887 | 14.492 | 11.057 |
| concurrent_8 | 583.572 | 768.038 | 14.415 | 10.961 |

Combined measured requests: 780.

Combined processed synthetic records: 10200.

No measured request failed in either benchmark.

Docker exhibited higher p95 latency and lower throughput
in the recorded scenarios.

Batching substantially improved record throughput.
Increasing concurrency increased latency without a
corresponding increase in individual-record throughput.

These observations apply only to the measured configuration.
They do not establish production capacity or statistical
significance across repeated benchmark runs.

## 14. Automated testing

Five independent serving test modules cover API contracts,
model loading, schemas, telemetry and operational metrics.

The independent Docker execution passed 254 serving tests
without the original dataset, trained model or API credentials.

| Test scope | Passed | Skipped | Failures | Coverage |
|---|---:|---:|---:|---:|
| Full local suite | 883 | 1 | 0 | 58.69% |
| Independent local suite | 853 | 1 | 0 | 56.96% |

### Serving statement coverage

| Module | Covered | Executable | Coverage |
|---|---:|---:|---:|
| api.py | 80 | 82 | 97.56% |
| metrics.py | 106 | 107 | 99.07% |
| model_service.py | 108 | 108 | 100.00% |
| schemas.py | 49 | 49 | 100.00% |
| telemetry.py | 74 | 74 | 100.00% |
| Total | 417 | 420 | 99.29% |

Statement coverage does not prove complete behavioral
correctness or production readiness.

## 15. Continuous integration

The five serving test modules are included in both
the Python quality gate and Docker validation jobs.

The minimum independent global coverage threshold is 51%.

Local workflow configuration and independent Docker tests
were validated.

Remote GitHub Actions validation of this block is pending
at the time of writing.

## 16. Evidence and privacy

Validation artifacts are available in:

[Model serving evidence](../evidencias/mlops_maturity/05_serving/)

The original ten evidence files were verified by SHA256.

Six personal path occurrences and two email-like patterns
were removed from XML evidence while preserving test
counts, results and execution times.

The pattern-based privacy inspection found no unresolved
matches within its defined scope.

## 17. Limitations

- Academic and synthetic use only.
- No approval for real hiring decisions.
- No production authentication or authorization certification.
- No production load or availability certification.
- One benchmark run per environment.
- One server worker.
- Repeated synthetic inputs.
- No distributed load testing.
- No automatic retraining or model promotion.
- No comprehensive penetration test.
- Statement coverage is not equivalent to exhaustive testing.

## 18. Conclusion

The implementation establishes a reproducible academic
model-serving layer with typed contracts, verified model
integrity, operational telemetry, container isolation,
automated tests and measured performance.

Technical serving validation does not alter the original
scientific assessment.

**Production deployment decision: NO-GO.**
