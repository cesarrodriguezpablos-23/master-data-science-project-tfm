"""Academic REST API for SmartRecruit AI."""

import os

from contextlib import asynccontextmanager
from time import perf_counter
from uuid import uuid4

from starlette.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError

from src.serving.telemetry import InferenceTelemetry

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from src.serving.model_service import (
    AcademicModelService,
    ModelUnavailableError,
    InferenceError,
    MODEL_NAME,
    MODEL_SHA256,
    FEATURES,
)

from src.serving.schemas import (
    PredictionInput,
    PredictionResponse,
    BatchPredictionInput,
    BatchPredictionResponse,
    GovernanceMetadata,
)


def create_app(
    model_service: AcademicModelService | None = None,
    telemetry: InferenceTelemetry | None = None,
) -> FastAPI:
    """Create an isolated academic inference application."""

    service = (
        model_service
        if model_service is not None
        else AcademicModelService()
    )

    event_store = (
        telemetry
        if telemetry is not None
        else InferenceTelemetry()
    )

    academic_enabled = (
        os.getenv(
            "SMARTRECRUIT_ACADEMIC_INFERENCE",
            "",
        ) == "1"
    )

    @asynccontextmanager
    async def lifespan(application: FastAPI):

        try:
            if academic_enabled:
                service.load()

        except ModelUnavailableError:
            pass

        try:

            yield

        finally:

            event_store.close()

    application = FastAPI(
        title="SmartRecruit AI V2 - Academic Inference API",
        description=(
            "Verified academic Random Forest inference. "
            "Not approved for production deployment or "
            "automated hiring decisions."
        ),
        version="2.1.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    application.state.model_service = service
    application.state.telemetry = event_store
    application.state.academic_enabled = academic_enabled

    @application.middleware("http")
    async def monitor_request(request: Request, call_next):

        correlation_id = str(uuid4())
        started = perf_counter()
        status_code = 500

        try:

            if (
                request.method == "POST"
                and request.url.path.rstrip("/") in {
                    "/predict",
                    "/predict/batch",
                }
                and not academic_enabled
            ):

                response = JSONResponse(
                    status_code=403,
                    content={
                        "detail": "Academic inference is disabled.",
                        "code": "ACADEMIC_MODE_DISABLED",
                    },
                )

            else:

                response = await call_next(request)

        except Exception:

            response = JSONResponse(
                status_code=500,
                content={
                    "detail": "Internal service error.",
                    "code": "INTERNAL_ERROR",
                },
            )

        try:

            status_code = response.status_code

            response.headers["X-Correlation-ID"] = correlation_id

            response.headers["Cache-Control"] = "no-store"

            return response

        finally:

            latency = (perf_counter() - started) * 1000

            route = getattr(
                request.scope.get("route"),
                "path",
                "other",
            )

            await run_in_threadpool(
                event_store.record,
                {
                    "request_id": correlation_id,
                    "route": route,
                    "method": request.method,
                    "status_code": status_code,
                    "latency_ms": latency,
                },
            )

    @application.exception_handler(RequestValidationError)
    async def validation_handler(
        request: Request,
        exc: RequestValidationError,
    ):

        return JSONResponse(
            status_code=422,
            content={
                "detail": "Invalid academic inference input.",
                "code": "VALIDATION_ERROR",
            },
        )

    @application.exception_handler(ModelUnavailableError)
    async def unavailable_handler(
        request: Request,
        exc: ModelUnavailableError,
    ):

        return JSONResponse(
            status_code=503,
            content={
                "detail": "Academic model is unavailable.",
                "code": "MODEL_UNAVAILABLE",
            },
        )

    @application.exception_handler(InferenceError)
    async def inference_handler(
        request: Request,
        exc: InferenceError,
    ):

        return JSONResponse(
            status_code=500,
            content={
                "detail": "Academic inference failed.",
                "code": "INFERENCE_ERROR",
            },
        )

    @application.get(
        "/health",
        tags=["Operations"],
    )
    def health():

        return {
            "status": "ok",
            "service": "smartrecruit-academic-inference",
            "version": "2.1.0",
            "academic_inference_enabled": academic_enabled,
            "telemetry_enabled": event_store.enabled,
            "telemetry_write_failures": event_store.write_failures,
        }

    @application.get(
        "/ready",
        tags=["Operations"],
    )
    def readiness():

        if not academic_enabled:

            raise HTTPException(
                status_code=503,
                detail="Academic inference is disabled.",
            )

        if not service.is_loaded:

            raise HTTPException(
                status_code=503,
                detail="Academic model is not ready.",
            )

        return {
            "status": "ready",
            "model_loaded": True,
            "deployment_decision": "NO-GO",
        }

    @application.get(
        "/model/info",
        tags=["Model governance"],
    )
    def model_info():

        return {
            "model_name": MODEL_NAME,
            "model_sha256": MODEL_SHA256,
            "model_loaded": service.is_loaded,
            "algorithm": "RandomForestClassifier",
            "features": list(FEATURES),
            "classes": [0, 1],
            "maximum_batch_size": 100,
            "academic_inference_enabled": academic_enabled,
            "synthetic_data_only": True,
            "governance": (
                GovernanceMetadata().model_dump()
            ),
        }

    @application.post(
        "/predict",
        response_model=PredictionResponse,
        tags=["Academic inference"],
        responses={
            422: {
                "description": "Sanitized validation error",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "required": ["detail", "code"],
                            "properties": {
                                "detail": {"type": "string"},
                                "code": {"type": "string"},
                            },
                        },
                    },
                },
            },
            403: {"description": "Academic inference disabled"},
            503: {"description": "Model unavailable"},
            500: {"description": "Inference failed"},
        },
    )
    def predict(
        payload: PredictionInput,
    ) -> PredictionResponse:

        if not academic_enabled:

            raise HTTPException(
                status_code=403,
                detail="Academic inference is disabled.",
            )

        return service.predict(payload)

    @application.post(
        "/predict/batch",
        response_model=BatchPredictionResponse,
        tags=["Academic inference"],
        responses={
            422: {
                "description": "Sanitized validation error",
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "required": ["detail", "code"],
                            "properties": {
                                "detail": {"type": "string"},
                                "code": {"type": "string"},
                            },
                        },
                    },
                },
            },
            403: {"description": "Academic inference disabled"},
            503: {"description": "Model unavailable"},
            500: {"description": "Inference failed"},
        },
    )
    def predict_batch(
        payload: BatchPredictionInput,
    ) -> BatchPredictionResponse:

        if not academic_enabled:

            raise HTTPException(
                status_code=403,
                detail="Academic inference is disabled.",
            )

        return service.predict_batch(payload)

    return application


app = create_app()
