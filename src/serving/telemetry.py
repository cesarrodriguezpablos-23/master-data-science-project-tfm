"""Privacy-preserving academic inference telemetry."""

import json
import logging
import math
import os

from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path
from threading import RLock
from uuid import UUID


ALLOWED_ROUTES = frozenset({
    "/health",
    "/ready",
    "/model/info",
    "/predict",
    "/predict/batch",
    "/docs",
    "/redoc",
    "/openapi.json",
    "other",
})

ALLOWED_METHODS = frozenset({
    "GET",
    "POST",
    "HEAD",
    "OPTIONS",
    "PUT",
    "PATCH",
    "DELETE",
})

MAX_LOG_BYTES = 5 * 1024 * 1024
BACKUP_COUNT = 3

_LOGGER = logging.getLogger(__name__)


def sanitize_event(event: dict) -> dict:
    """Construct an event using only approved fields."""

    request_id = str(
        UUID(str(event["request_id"]))
    )

    route = event.get("route")
    method = event.get("method")
    status = event.get("status_code")
    latency = event.get("latency_ms")

    if type(status) is not int or not 100 <= status <= 599:

        raise ValueError("Invalid HTTP status.")

    if (
        type(latency) not in {int, float}
        or not math.isfinite(latency)
        or latency < 0
    ):

        raise ValueError("Invalid HTTP latency.")

    return {
        "schema_version": "1.0.0",
        "timestamp_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "event": "inference_http_request",
        "request_id": request_id,
        "route": (
            route
            if isinstance(route, str)
            and route in ALLOWED_ROUTES
            else "other"
        ),
        "method": (
            method
            if isinstance(method, str)
            and method in ALLOWED_METHODS
            else "other"
        ),
        "status_code": status,
        "status": (
            "success"
            if 200 <= status < 400
            else "error"
        ),
        "latency_ms": round(float(latency), 3),
        "deployment_decision": "NO-GO",
    }


class StrictRotatingHandler(RotatingFileHandler):
    """Propagate write failures to the telemetry store."""

    def handleError(self, record):

        raise OSError(
            "Telemetry write failed."
        ) from None


class InferenceTelemetry:
    """Independent single-process rotating event store."""

    def __init__(
        self,
        path: Path | None = None,
        max_bytes: int = MAX_LOG_BYTES,
        backup_count: int = BACKUP_COUNT,
    ):

        if type(max_bytes) is not int or max_bytes < 1024:
            raise ValueError("Invalid rotation size.")

        if type(backup_count) is not int or backup_count < 1:
            raise ValueError("Invalid backup count.")

        configured = os.getenv(
            "SMARTRECRUIT_INFERENCE_LOG",
            "",
        ).strip()

        self._path = (
            Path(path).resolve()
            if path is not None
            else Path(configured).resolve()
            if configured
            else None
        )

        self._max_bytes = max_bytes
        self._backup_count = backup_count
        self._handler = None
        self._lock = RLock()
        self._write_failures = 0

    @property
    def enabled(self) -> bool:

        return self._path is not None

    @property
    def write_failures(self) -> int:

        with self._lock:

            return self._write_failures

    def _open(self):

        self._path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self._handler = StrictRotatingHandler(
            self._path,
            maxBytes=self._max_bytes,
            backupCount=self._backup_count,
            encoding="utf-8",
            delay=True,
        )

        self._handler.setFormatter(
            logging.Formatter("%(message)s")
        )

    def record(self, event: dict) -> bool:
        """Write a sanitized event without exposing request data."""

        if not self.enabled:

            return False

        with self._lock:

            try:

                safe_event = sanitize_event(event)

                payload = json.dumps(
                    safe_event,
                    ensure_ascii=True,
                    allow_nan=False,
                )

                if self._handler is None:

                    self._open()

                record = logging.LogRecord(
                    name="smartrecruit.inference",
                    level=logging.INFO,
                    pathname="",
                    lineno=0,
                    msg=payload,
                    args=(),
                    exc_info=None,
                )

                self._handler.handle(record)

                return True

            except Exception:

                self._write_failures += 1

                _LOGGER.warning(
                    "Inference telemetry event not persisted."
                )

                return False

    def close(self) -> None:
        """Release the active file handler."""

        with self._lock:

            if self._handler is not None:

                try:

                    self._handler.close()

                finally:

                    self._handler = None
