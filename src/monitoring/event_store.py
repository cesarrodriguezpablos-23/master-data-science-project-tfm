"""Privacy-preserving operational event storage."""

import json
import math
import os
import re

from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path
from threading import RLock


_LOCK = RLock()
_HANDLER = None
_HANDLER_PATH = None

ALLOWED_OPERATIONS = frozenset({
    "analyze_job",
    "extract_job_description",
    "generate_interview",
})

ALLOWED_MODELS = frozenset({
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
})

ALLOWED_ERROR_TYPES = frozenset({
    "APIError",
    "ClientError",
    "ServerError",
    "TimeoutException",
    "ConnectTimeout",
    "ReadTimeout",
    "WriteTimeout",
    "PoolTimeout",
    "NetworkError",
    "ConnectError",
    "ReadError",
    "WriteError",
    "CloseError",
})


def _safe_identifier(value, pattern):
    """Accept only identifiers with the expected format."""

    if isinstance(value, str) and re.fullmatch(pattern, value):
        return value

    return None


def _safe_count(value):
    """Reject invalid numerical metadata."""

    if type(value) is int and value >= 0:
        return value

    return None


def _safe_cost(value):
    """Accept finite non-negative cost estimates."""

    if (
        type(value) in {int, float}
        and 0 <= value <= 1_000_000_000
        and math.isfinite(value)
    ):
        return float(value)

    return None


def _sanitize_llm_metadata(event):
    """Allow only explicitly defined LLM telemetry fields."""

    fields = (
        "input_tokens",
        "output_tokens",
        "thinking_tokens",
        "cached_tokens",
        "total_tokens",
    )

    result = {
        field: _safe_count(event.get(field))
        for field in fields
    }

    result["request_id"] = _safe_identifier(
        event.get("request_id"),
        r"[0-9a-f]{32}",
    )

    result["request_sequence"] = _safe_count(
        event.get("request_sequence")
    )

    result["prompt_version"] = _safe_identifier(
        event.get("prompt_version"),
        r"[0-9]{1,4}[.][0-9]{1,4}[.][0-9]{1,4}",
    )

    result["base_prompt_sha256"] = _safe_identifier(
        event.get("base_prompt_sha256"),
        r"[0-9a-f]{64}",
    )

    result["usage_available"] = any(
        result[field] is not None
        for field in fields
    )

    result["estimated_cost_usd"] = (
        _safe_cost(event.get("estimated_cost_usd"))
        if result["usage_available"]
        else None
    )

    return result


def sanitize_event(event):
    """Build an event from explicitly allowed fields."""

    operation = event.get("operation")
    model = event.get("model")
    status = event.get("status")
    attempt = event.get("attempt")
    latency = event.get("latency_ms")
    error_code = event.get("error_code")
    error_type = event.get("error_type")

    if status not in {"success", "error"}:
        raise ValueError("Invalid event status.")

    if type(attempt) is not int or attempt < 1:
        raise ValueError("Invalid attempt.")

    if (
        type(latency) not in {int, float}
        or not math.isfinite(latency)
        or latency < 0
    ):
        raise ValueError("Invalid latency.")

    if (
        type(error_code) is not int
        or not 100 <= error_code <= 599
    ):
        error_code = None

    return {
        "schema_version": "1.1.0",
        **_sanitize_llm_metadata(event),
        "timestamp_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "event": "llm_request",
        "operation": (
            operation
            if operation in ALLOWED_OPERATIONS
            else "other"
        ),
        "model": (
            model
            if model in ALLOWED_MODELS
            else "other"
        ),
        "attempt": attempt,
        "status": status,
        "latency_ms": round(float(latency), 2),
        "fallback": event.get("fallback") is True,
        "error_code": error_code,
        "error_type": (
            error_type
            if error_type in ALLOWED_ERROR_TYPES
            else "other" if error_type else None
        ),
    }


def close_event_store():
    """Release the active file handler."""

    global _HANDLER, _HANDLER_PATH

    with _LOCK:
        if _HANDLER is not None:
            _HANDLER.close()

        _HANDLER = None
        _HANDLER_PATH = None


def record_event(event):
    """Persist sanitized events when monitoring is enabled."""

    global _HANDLER, _HANDLER_PATH

    configured_path = os.getenv(
        "SMARTRECRUIT_MONITORING_LOG",
        "",
    ).strip()

    if not configured_path:
        return False

    safe_event = sanitize_event(event)
    path = Path(configured_path).resolve()

    with _LOCK:

        if _HANDLER_PATH != path:

            close_event_store()

            path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            _HANDLER = RotatingFileHandler(
                path,
                maxBytes=5 * 1024 * 1024,
                backupCount=3,
                encoding="utf-8",
            )

            _HANDLER_PATH = path

        payload = json.dumps(
            safe_event,
            ensure_ascii=True,
            allow_nan=False,
        )

        stream = _HANDLER.stream

        if stream is None:
            stream = _HANDLER._open()
            _HANDLER.stream = stream

        size = len((payload + "\n").encode("utf-8"))

        stream.seek(0, os.SEEK_END)

        if stream.tell() + size > _HANDLER.maxBytes:
            _HANDLER.doRollover()
            stream = _HANDLER.stream

        stream.write(payload + "\n")
        stream.flush()

    return True
