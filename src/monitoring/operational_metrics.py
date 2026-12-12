"""Aggregate operational metrics without personal data."""

import json
import math

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from src.monitoring.event_store import (
    sanitize_event,
)


def load_events(path, include_rotated=True):
    """Read valid events from active and rotated JSONL files."""

    path = Path(path)

    paths = []

    if include_rotated:
        paths.extend(
            path.with_name(f"{path.name}.{index}")
            for index in range(3, 0, -1)
        )

    paths.append(path)

    events = []
    invalid_lines = 0
    files_read = 0

    for filename in paths:

        if not filename.is_file():
            continue

        files_read += 1

        with filename.open("rb") as stream:

            for line in stream:

                if not line.strip():
                    continue

                try:

                    raw = json.loads(line.decode("utf-8"))

                    if not isinstance(raw, dict):
                        raise ValueError("Invalid event.")

                    if raw.get("schema_version") not in {"1.0.0", "1.1.0"}:
                        raise ValueError("Invalid schema.")

                    if raw.get("event") != "llm_request":
                        raise ValueError("Invalid event type.")

                    timestamp = datetime.fromisoformat(
                        raw["timestamp_utc"]
                    )

                    if timestamp.utcoffset() is None:
                        raise ValueError("Missing timezone.")

                    event = sanitize_event(raw)

                    event["timestamp_utc"] = (
                        timestamp.astimezone(
                            timezone.utc
                        ).isoformat()
                    )

                    events.append(event)

                except (
                    ValueError,
                    TypeError,
                    KeyError,
                    OverflowError,
                ):

                    invalid_lines += 1

    events.sort(
        key=lambda event: datetime.fromisoformat(event["timestamp_utc"])
    )

    return {
        "events": events,
        "invalid_lines": invalid_lines,
        "files_read": files_read,
    }


def percentage(count, total):

    if total == 0:
        return None

    return round(count / total * 100, 4)


def latency_summary(values):

    if not values:

        return {
            "mean": None,
            "min": None,
            "max": None,
            "p50": None,
            "p95": None,
            "p99": None,
        }

    if any(
        not math.isfinite(value) or value < 0
        for value in values
    ):
        raise ValueError("Invalid latency values.")

    return {
        "mean": round(float(np.mean(values)), 2),
        "min": round(float(np.min(values)), 2),
        "max": round(float(np.max(values)), 2),
        "p50": round(float(np.percentile(values, 50)), 2),
        "p95": round(float(np.percentile(values, 95)), 2),
        "p99": round(float(np.percentile(values, 99)), 2),
    }


def summarize_events(events):

    total = len(events)

    successes = sum(
        event["status"] == "success"
        for event in events
    )

    errors = sum(
        event["status"] == "error"
        for event in events
    )

    retries = sum(
        event["attempt"] > 1
        for event in events
    )

    fallbacks = sum(
        event["fallback"] is True
        for event in events
    )

    error_codes = Counter(
        str(event["error_code"])
        if event["error_code"] is not None
        else "unknown"
        for event in events
        if event["status"] == "error"
    )

    return {
        "total_attempts": total,
        "successful_attempts": successes,
        "failed_attempts": errors,
        "retry_attempts": retries,
        "fallback_attempts": fallbacks,
        "success_rate_percent": percentage(
            successes, total
        ),
        "error_rate_percent": percentage(
            errors, total
        ),
        "retry_rate_percent": percentage(
            retries, total
        ),
        "fallback_rate_percent": percentage(
            fallbacks, total
        ),
        "latency_ms": latency_summary([
            event["latency_ms"]
            for event in events
        ]),
        "successful_latency_ms": latency_summary([
            event["latency_ms"]
            for event in events
            if event["status"] == "success"
        ]),
        "error_codes": dict(
            sorted(error_codes.items())
        ),
    }


def build_operational_report(path):

    loaded = load_events(path)

    events = loaded["events"]

    by_model = {}
    by_operation = {}

    for model in sorted({
        event["model"]
        for event in events
    }):

        by_model[model] = summarize_events([
            event
            for event in events
            if event["model"] == model
        ])

    for operation in sorted({
        event["operation"]
        for event in events
    }):

        by_operation[operation] = summarize_events([
            event
            for event in events
            if event["operation"] == operation
        ])

    return {
        "schema_version": "1.0.0",
        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "metric_scope": "provider_attempts",
        "data_available": bool(events),
        "files_read": loaded["files_read"],
        "invalid_lines": loaded["invalid_lines"],
        "period_start_utc": (
            events[0]["timestamp_utc"]
            if events else None
        ),
        "period_end_utc": (
            events[-1]["timestamp_utc"]
            if events else None
        ),
        "overall": summarize_events(events),
        "by_model": by_model,
        "by_operation": by_operation,
        "raw_events_included": False,
        "personal_data_included": False,
        "deployment_approved": False,
    }
