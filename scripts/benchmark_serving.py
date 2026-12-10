"""Reproducible local benchmark for academic inference."""

import argparse
import json
import math
import os
import platform
import time

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
from statistics import mean

import httpx

from src.serving.metrics import percentile
from src.serving.model_service import MODEL_SHA256


BASE_URL = "http://127.0.0.1:8000"

SYNTHETIC_RECORD = {
    "required_skills_count": 3,
    "required_hard_skills_count": 4,
    "required_programming_count": 2,
    "required_tools_count": 2,
    "required_experience_years": 2,
    "contract_type": "permanent",
    "expertise_count": 1,
    "job_age_days": 15,
}

SCENARIOS = (
    ("single", 100, 1, 1),
    ("batch_10", 30, 10, 1),
    ("batch_50", 30, 50, 1),
    ("batch_100", 30, 100, 1),
    ("concurrent_4", 100, 1, 4),
    ("concurrent_8", 100, 1, 8),
)


def latency_summary(values):

    return {
        "mean": round(mean(values), 3) if values else None,
        "min": round(min(values), 3) if values else None,
        "max": round(max(values), 3) if values else None,
        "p50": percentile(values, 0.50),
        "p95": percentile(values, 0.95),
        "p99": percentile(values, 0.99),
    }


def validate_governance(body):

    governance = body["governance"]

    if (
        governance["deployment_decision"] != "NO-GO"
        or governance["deployment_approved"] is not False
        or governance["automated_hiring_allowed"] is not False
    ):

        raise ValueError("Invalid governance metadata.")

    if body["model_sha256"] != MODEL_SHA256:

        raise ValueError("Unexpected model artifact.")


def execute_request(client, batch_size):

    endpoint = (
        "/predict"
        if batch_size == 1
        else "/predict/batch"
    )

    payload = (
        SYNTHETIC_RECORD
        if batch_size == 1
        else {
            "records": [
                SYNTHETIC_RECORD.copy()
                for _ in range(batch_size)
            ]
        }
    )

    start = time.perf_counter()

    try:

        response = client.post(
            endpoint,
            json=payload,
        )

        elapsed = (
            time.perf_counter() - start
        ) * 1000

        response.raise_for_status()

        body = response.json()

        validate_governance(body)

        if batch_size == 1:

            predictions = [body["prediction"]]

        else:

            predictions = body["predictions"]

            if body["count"] != batch_size:

                raise ValueError("Invalid batch count.")

        if len(predictions) != batch_size:

            raise ValueError("Invalid response size.")

        for prediction in predictions:

            p0 = prediction["probability_class_0"]
            p1 = prediction["probability_class_1"]

            if (
                not math.isfinite(p0)
                or not math.isfinite(p1)
                or not 0 <= p0 <= 1
                or not 0 <= p1 <= 1
                or not math.isclose(
                    p0 + p1,
                    1.0,
                    abs_tol=1e-8,
                )
                or prediction["predicted_class"] not in (0, 1)
            ):

                raise ValueError("Invalid prediction.")

        internal = float(body["latency_ms"])

        if not math.isfinite(internal) or internal < 0:

            raise ValueError("Invalid internal latency.")

        return {
            "success": True,
            "http_status": response.status_code,
            "http_latency_ms": elapsed,
            "inference_latency_ms": internal,
            "records": batch_size,
        }

    except Exception as error:

        return {
            "success": False,
            "error_type": type(error).__name__,
            "records": 0,
        }


def run_scenario(
    client,
    name,
    requests,
    batch_size,
    concurrency,
):

    start = time.perf_counter()

    if concurrency == 1:

        results = [
            execute_request(client, batch_size)
            for _ in range(requests)
        ]

    else:

        with ThreadPoolExecutor(
            max_workers=concurrency
        ) as executor:

            results = list(
                executor.map(
                    lambda _: execute_request(
                        client,
                        batch_size,
                    ),
                    range(requests),
                )
            )

    duration = time.perf_counter() - start

    successful = [
        result
        for result in results
        if result["success"]
    ]

    errors = len(results) - len(successful)

    records = sum(
        result["records"]
        for result in successful
    )

    report = {
        "scenario": name,
        "requests": requests,
        "batch_size": batch_size,
        "concurrency": concurrency,
        "successful_requests": len(successful),
        "failed_requests": errors,
        "error_rate": round(errors / requests, 6),
        "processed_records": records,
        "duration_seconds": round(duration, 6),
        "requests_per_second": round(
            len(successful) / duration, 3
        ),
        "records_per_second": round(
            records / duration, 3
        ),
        "http_latency_ms": latency_summary([
            result["http_latency_ms"]
            for result in successful
        ]),
        "inference_latency_ms": latency_summary([
            result["inference_latency_ms"]
            for result in successful
        ]),
        "error_types": sorted({
            result["error_type"]
            for result in results
            if not result["success"]
        }),
    }

    print(
        f"{name}: "
        f"{len(successful)}/{requests} successful | "
        f"p95={report['http_latency_ms']['p95']} ms | "
        f"records/s={report['records_per_second']}",
        flush=True,
    )

    return report


def verify_parity(client):

    single = client.post(
        "/predict",
        json=SYNTHETIC_RECORD,
    )

    single.raise_for_status()

    batch = client.post(
        "/predict/batch",
        json={
            "records": [
                SYNTHETIC_RECORD.copy()
                for _ in range(10)
            ]
        },
    )

    batch.raise_for_status()

    single_body = single.json()
    batch_body = batch.json()

    validate_governance(single_body)
    validate_governance(batch_body)

    expected = single_body["prediction"]

    if batch_body["count"] != 10:

        raise ValueError("Invalid parity batch count.")

    if len(batch_body["predictions"]) != 10:

        raise ValueError("Invalid parity response size.")

    for actual in batch_body["predictions"]:

        if actual["predicted_class"] != expected["predicted_class"]:

            raise ValueError("Class parity failed.")

        for key in (
            "probability_class_0",
            "probability_class_1",
        ):

            if not math.isclose(
                actual[key],
                expected[key],
                rel_tol=0,
                abs_tol=1e-10,
            ):

                raise ValueError("Probability parity failed.")

    return True


def main():

    parser = argparse.ArgumentParser(
        description="Local synthetic academic benchmark"
    )

    parser.add_argument(
        "--output",
        type=Path,
        required=True,
    )

    args = parser.parse_args()

    if args.output.exists():

        raise FileExistsError(
            "Benchmark output already exists."
        )

    started = datetime.now(timezone.utc)

    with httpx.Client(
        base_url=BASE_URL,
        timeout=60.0,
        trust_env=False,
        limits=httpx.Limits(
            max_connections=8,
            max_keepalive_connections=8,
        ),
    ) as client:

        health = client.get("/health")
        health.raise_for_status()

        readiness = client.get("/ready")
        readiness.raise_for_status()

        metadata = client.get("/model/info")
        metadata.raise_for_status()

        if metadata.json()["model_sha256"] != MODEL_SHA256:

            raise ValueError("Unexpected model.")

        if not health.json()["academic_inference_enabled"]:

            raise ValueError("Academic mode is disabled.")

        if not health.json()["telemetry_enabled"]:

            raise ValueError("Telemetry is disabled.")

        print("Service readiness: PASS", flush=True)

        for _ in range(10):

            if not execute_request(client, 1)["success"]:

                raise RuntimeError("Warm-up failed.")

        print("Warm-up: 10/10 PASS", flush=True)

        parity = verify_parity(client)

        print("Single/batch parity: PASS", flush=True)

        scenarios = [
            run_scenario(client, *scenario)
            for scenario in SCENARIOS
        ]

        final_health = client.get("/health")

        final_health.raise_for_status()

        telemetry_failures = final_health.json()[
            "telemetry_write_failures"
        ]

    failures = sum(
        item["failed_requests"]
        for item in scenarios
    )

    report = {
        "schema_version": "1.0.0",
        "started_utc": started.isoformat(),
        "finished_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "purpose": "academic_research",
        "synthetic_data_only": True,
        "deployment_decision": "NO-GO",
        "model_sha256": MODEL_SHA256,
        "environment": {
            "python": platform.python_version(),
            "system": platform.system(),
            "architecture": platform.machine(),
            "logical_cpus": os.cpu_count(),
            "dependencies": {
                package: version(package)
                for package in (
                    "fastapi",
                    "uvicorn",
                    "httpx",
                    "pydantic",
                    "scikit-learn",
                    "numpy",
                    "pandas",
                    "joblib",
                )
            },
        },
        "warmup_requests": 10,
        "single_batch_parity": parity,
        "measured_requests": sum(
            item["requests"]
            for item in scenarios
        ),
        "successful_requests": sum(
            item["successful_requests"]
            for item in scenarios
        ),
        "failed_requests": failures,
        "processed_records": sum(
            item["processed_records"]
            for item in scenarios
        ),
        "telemetry_write_failures": telemetry_failures,
        "scenarios": scenarios,
        "production_capacity_validated": False,
        "status": (
            "PASS"
            if failures == 0 and telemetry_failures == 0
            else "FAIL"
        ),
    }

    args.output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with args.output.open(
        "x",
        encoding="utf-8",
    ) as stream:

        json.dump(
            report,
            stream,
            indent=2,
            allow_nan=False,
        )

    print("Report:", args.output)
    print("Measured requests:", report["measured_requests"])
    print("Processed records:", report["processed_records"])
    print("Failed requests:", failures)
    print("Telemetry write failures:", telemetry_failures)
    print("Benchmark status:", report["status"])

    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":

    raise SystemExit(main())
