"""Centralized Gemini resilience and operational logging."""

import json
import logging
import os
import time
from uuid import uuid4

import httpx

from google.genai import errors, types

from src.recruitment.llm_telemetry import (
    build_prompt_trace,
    extract_usage,
)

from src.monitoring.event_store import (
    record_event,
    sanitize_event,
)


logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.propagate = False

if not any(
    getattr(handler, "smartrecruit_llm", False)
    for handler in logger.handlers
):
    handler = logging.StreamHandler()
    handler.smartrecruit_llm = True
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)


DEFAULT_PRIMARY_MODEL = "gemini-3.5-flash"
DEFAULT_FALLBACK_MODEL = "gemini-3.5-flash-lite"

RETRYABLE_CODES = frozenset({
    408, 429, 500, 502, 503, 504
})

FALLBACK_CODES = RETRYABLE_CODES | {404}


class RequestBudget:
    """Shared limit for provider requests."""

    def __init__(self, limit=6):
        if limit < 1:
            raise ValueError("Request limit must be positive.")

        self.limit = limit
        self.used = 0

    def consume(self):
        if self.used >= self.limit:
            raise RuntimeError(
                "Gemini request budget exhausted."
            )

        self.used += 1


def build_http_options():
    """Configure SDK timeout and disable internal retries."""

    return types.HttpOptions(
        timeout=60000,
        retry_options=types.HttpRetryOptions(
            attempts=1,
        ),
    )


def _log_event(
    operation,
    model,
    attempt,
    status,
    elapsed,
    error_code=None,
    error_type=None,
    fallback=False,
    request_id=None,
    request_sequence=None,
    telemetry=None,
):
    event = {
        "event": "llm_request",
        "operation": operation,
        "model": model,
        "attempt": attempt,
        "status": status,
        "latency_ms": round(elapsed * 1000, 2),
        "error_code": error_code,
        "error_type": error_type,
        "fallback": fallback,
        "request_id": request_id,
        "request_sequence": request_sequence,
        **build_prompt_trace(operation),
        **(telemetry or extract_usage(None, model)),
    }

    level = (
        logging.INFO
        if status == "success"
        else logging.WARNING
    )

    logger.log(
        level,
        json.dumps(sanitize_event(event), ensure_ascii=True),
    )

    try:
        record_event(event)
    except Exception:
        logger.warning(
            "Operational monitoring write failed."
        )


def generate_content(
    client,
    *,
    model,
    contents,
    config,
    operation,
    max_attempts=2,
    base_delay=1.0,
    budget=None,
):
    """Generate content with bounded retries and fallback."""

    if max_attempts < 1:
        raise ValueError("max_attempts must be positive.")

    if base_delay < 0:
        raise ValueError("base_delay cannot be negative.")

    if budget is None:
        budget = RequestBudget(limit=2 * max_attempts)

    primary = model or DEFAULT_PRIMARY_MODEL

    fallback = os.getenv(
        "GEMINI_FALLBACK_MODEL",
        DEFAULT_FALLBACK_MODEL,
    ).strip()

    models = list(dict.fromkeys(
        item for item in (primary, fallback) if item
    ))

    last_error = None
    request_id = uuid4().hex
    request_sequence = 0

    for current_model in models:

        for attempt in range(1, max_attempts + 1):

            budget.consume()
            request_sequence += 1

            started = time.perf_counter()

            try:
                response = client.models.generate_content(
                    model=current_model,
                    contents=contents,
                    config=config,
                )

                _log_event(
                    operation=operation,
                    model=current_model,
                    attempt=attempt,
                    status="success",
                    elapsed=time.perf_counter() - started,
                    fallback=current_model != primary,
                    request_id=request_id,
                    request_sequence=request_sequence,
                    telemetry=extract_usage(
                        response, current_model
                    ),
                )

                return response

            except (
                errors.APIError,
                httpx.TimeoutException,
                httpx.NetworkError,
            ) as exc:

                last_error = exc
                if isinstance(exc, httpx.TimeoutException):
                    code = 408
                elif isinstance(exc, httpx.NetworkError):
                    code = 503
                else:
                    code = getattr(exc, "code", None)

                _log_event(
                    operation=operation,
                    model=current_model,
                    attempt=attempt,
                    status="error",
                    elapsed=time.perf_counter() - started,
                    error_code=code,
                    error_type=type(exc).__name__,
                    fallback=current_model != primary,
                    request_id=request_id,
                    request_sequence=request_sequence,
                )

                if code not in FALLBACK_CODES:
                    raise

                if (
                    code in RETRYABLE_CODES
                    and attempt < max_attempts
                ):
                    time.sleep(
                        base_delay * (2 ** (attempt - 1))
                    )
                    continue

                break

    if last_error is not None:
        raise last_error

    raise RuntimeError("No Gemini model configured.")
