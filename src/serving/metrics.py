"""Aggregate academic inference operational metrics."""

import argparse
import json
import math

from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from uuid import UUID

from src.serving.telemetry import (
    ALLOWED_ROUTES,
    ALLOWED_METHODS,
    BACKUP_COUNT,
)


def percentile(values, quantile):
    """Calculate a linearly interpolated percentile."""

    if not 0 <= quantile <= 1:
        raise ValueError("Invalid quantile.")

    if not values:
        return None

    ordered = sorted(values)

    position = (len(ordered) - 1) * quantile

    lower = math.floor(position)
    upper = math.ceil(position)

    weight = position - lower

    return round(
        ordered[lower]
        + weight * (ordered[upper] - ordered[lower]),
        3,
    )


def validate_event(event):
    """Validate persisted telemetry without retaining raw input."""

    if not isinstance(event, dict):
        raise ValueError("Invalid event.")

    if event.get("schema_version") != "1.0.0":
        raise ValueError("Invalid schema version.")

    if event.get("event") != "inference_http_request":
        raise ValueError("Invalid event type.")

    identifier = str(UUID(str(event["request_id"])))

    route = event["route"]
    method = event["method"]
    status = event["status_code"]
    latency = event["latency_ms"]

    if route not in ALLOWED_ROUTES:
        raise ValueError("Invalid route.")

    if method not in ALLOWED_METHODS | {"other"}:
        raise ValueError("Invalid method.")

    if type(status) is not int or not 100 <= status <= 599:
        raise ValueError("Invalid HTTP status.")

    if (
        type(latency) not in {int, float}
        or not math.isfinite(latency)
        or latency < 0
    ):
        raise ValueError("Invalid latency.")

    if event.get("deployment_decision") != "NO-GO":
        raise ValueError("Invalid governance metadata.")

    expected_status = (
        "success"
        if 200 <= status < 400
        else "error"
    )

    if event.get("status") != expected_status:
        raise ValueError("Inconsistent event status.")

    return {
        "request_id": identifier,
        "route": route,
        "method": method,
        "status_code": status,
        "latency_ms": float(latency),
    }


def load_events(path, backup_count=BACKUP_COUNT):
    """Read active and rotated telemetry files."""

    path = Path(path)

    if type(backup_count) is not int or backup_count < 0:
        raise ValueError("Invalid backup count.")

    files = [
        path.with_name(f"{path.name}.{index}")
        for index in range(backup_count, 0, -1)
    ] + [path]

    events = []
    identifiers = set()

    invalid = 0
    duplicates = 0
    unreadable = 0
    files_read = 0

    for filename in files:

        if not filename.exists():
            continue

        try:

            with filename.open("rb") as stream:

                for line in stream:

                    try:

                        event = validate_event(
                            json.loads(line.decode("utf-8"))
                        )

                    except (
                        ValueError,
                        TypeError,
                        KeyError,
                        OverflowError,
                    ):

                        invalid += 1
                        continue

                    identifier = event["request_id"]

                    if identifier in identifiers:

                        duplicates += 1
                        continue

                    identifiers.add(identifier)

                    events.append(event)

            files_read += 1

        except OSError:

            unreadable += 1

    return {
        "events": events,
        "invalid_events": invalid,
        "duplicate_events": duplicates,
        "unreadable_files": unreadable,
        "files_read": files_read,
    }


def summarize_events(events):
    """Calculate aggregate HTTP and latency indicators."""

    total = len(events)

    codes = Counter(
        event["status_code"]
        for event in events
    )

    latencies = [
        event["latency_ms"]
        for event in events
    ]

    successes = sum(
        count
        for code, count in codes.items()
        if 200 <= code < 400
    )

    client_errors = sum(
        count
        for code, count in codes.items()
        if 400 <= code < 500
    )

    server_errors = sum(
        count
        for code, count in codes.items()
        if 500 <= code < 600
    )

    errors = total - successes

    return {
        "total_requests": total,
        "successful_requests": successes,
        "error_requests": errors,
        "client_errors": client_errors,
        "server_errors": server_errors,
        "success_rate": (
            round(successes / total, 6)
            if total else None
        ),
        "error_rate": (
            round(errors / total, 6)
            if total else None
        ),
        "status_codes": {
            str(code): count
            for code, count in sorted(codes.items())
        },
        "latency_ms": {
            "mean": (
                round(mean(latencies), 3)
                if latencies else None
            ),
            "min": min(latencies) if latencies else None,
            "max": max(latencies) if latencies else None,
            "p50": percentile(latencies, 0.50),
            "p95": percentile(latencies, 0.95),
            "p99": percentile(latencies, 0.99),
        },
    }


def build_report(path):
    """Build a privacy-preserving operational report."""

    loaded = load_events(path)

    events = loaded.pop("events")

    groups = defaultdict(list)

    for event in events:

        groups[event["route"]].append(event)

    data_quality_ok = not any(
        loaded[key]
        for key in (
            "invalid_events",
            "duplicate_events",
            "unreadable_files",
        )
    )

    if not events:

        status = "insufficient_data"

    elif not data_quality_ok:

        status = "degraded_data_quality"

    else:

        status = "available"

    return {
        "schema_version": "1.0.0",
        "status": status,
        "deployment_decision": "NO-GO",
        "data_quality_ok": data_quality_ok,
        "data_quality": loaded,
        "overall": summarize_events(events),
        "by_endpoint": {
            route: summarize_events(records)
            for route, records in sorted(groups.items())
        },
    }


def main():
    """Expose aggregate metrics through a local CLI."""

    parser = argparse.ArgumentParser(
        description="Academic inference operational metrics"
    )

    parser.add_argument(
        "--log",
        type=Path,
        required=True,
    )

    args = parser.parse_args()

    report = build_report(args.log)

    print(
        json.dumps(
            report,
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()
