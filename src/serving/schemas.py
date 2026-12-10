"""Validated contracts for academic model inference."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field


NonNegativeNumber = Annotated[
    float,
    Field(
        ge=0,
        strict=True,
        allow_inf_nan=False,
    ),
]

Probability = Annotated[
    float,
    Field(
        ge=0,
        le=1,
        allow_inf_nan=False,
    ),
]


class StrictSchema(BaseModel):
    """Reject undeclared fields and implicit coercion."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        allow_inf_nan=False,
    )


class PredictionInput(StrictSchema):
    """Eight features expected by the academic reference model."""

    required_skills_count: NonNegativeNumber | None
    required_hard_skills_count: NonNegativeNumber | None
    required_programming_count: NonNegativeNumber | None
    required_tools_count: NonNegativeNumber | None
    required_experience_years: NonNegativeNumber | None

    contract_type: Literal[
        "freelance",
        "permanent",
    ]

    expertise_count: NonNegativeNumber | None
    job_age_days: NonNegativeNumber | None


class BatchPredictionInput(StrictSchema):
    """Bounded batch of academic inference inputs."""

    records: Annotated[
        list[PredictionInput],
        Field(min_length=1, max_length=100),
    ]


class PredictionResult(StrictSchema):
    """Experimental prediction without hiring recommendations."""

    predicted_class: Literal[0, 1]
    probability_class_0: Probability
    probability_class_1: Probability


class GovernanceMetadata(StrictSchema):
    """Mandatory scientific governance information."""

    purpose: Literal["academic_research"] = "academic_research"
    deployment_approved: Literal[False] = False
    deployment_decision: Literal["NO-GO"] = "NO-GO"
    human_review_required: Literal[True] = True
    automated_hiring_allowed: Literal[False] = False


class PredictionResponse(StrictSchema):
    """Single academic inference response."""

    request_id: str
    model_name: str
    model_sha256: str
    prediction: PredictionResult
    latency_ms: NonNegativeNumber
    governance: GovernanceMetadata


class BatchPredictionResponse(StrictSchema):
    """Batch academic inference response."""

    request_id: str
    model_name: str
    model_sha256: str
    count: Annotated[int, Field(ge=1, le=100)]
    predictions: list[PredictionResult]
    latency_ms: NonNegativeNumber
    governance: GovernanceMetadata


class HealthResponse(StrictSchema):
    """Service availability and scientific governance."""

    status: Literal["ready", "unavailable"]
    model_loaded: bool
    governance: GovernanceMetadata


class ErrorResponse(StrictSchema):
    """Sanitized service error."""

    error_code: str
    message: str
