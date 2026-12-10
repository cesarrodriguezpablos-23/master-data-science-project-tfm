"""Independent tests for academic inference schemas."""

import pytest

from pydantic import ValidationError

from src.serving.schemas import (
    PredictionInput,
    BatchPredictionInput,
    GovernanceMetadata,
)


@pytest.fixture
def sample():
    """Return a synthetic inference record."""

    return {
        "required_skills_count": 3,
        "required_hard_skills_count": 4,
        "required_programming_count": 2,
        "required_tools_count": 2,
        "required_experience_years": 2,
        "contract_type": "permanent",
        "expertise_count": 1,
        "job_age_days": 15,
    }


def test_valid_prediction_input(sample):

    result = PredictionInput.model_validate(sample)

    for name, value in sample.items():
        assert getattr(result, name) == value


@pytest.mark.parametrize(
    "field",
    [
        "required_skills_count",
        "required_hard_skills_count",
        "required_programming_count",
        "required_tools_count",
        "required_experience_years",
        "contract_type",
        "expertise_count",
        "job_age_days",
    ],
)
def test_missing_required_field(sample, field):

    del sample[field]

    with pytest.raises(ValidationError):
        PredictionInput.model_validate(sample)


@pytest.mark.parametrize(
    "field",
    [
        "required_skills_count",
        "required_hard_skills_count",
        "required_programming_count",
        "required_tools_count",
        "required_experience_years",
        "expertise_count",
        "job_age_days",
    ],
)
def test_negative_numeric_value_rejected(sample, field):

    sample[field] = -1

    with pytest.raises(ValidationError):
        PredictionInput.model_validate(sample)


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_non_finite_experience_rejected(sample, value):

    sample["required_experience_years"] = value

    with pytest.raises(ValidationError):
        PredictionInput.model_validate(sample)


@pytest.mark.parametrize(
    "field,value",
    [
        ("candidate_id", "synthetic-id"),
        ("email", "synthetic@example.invalid"),
        ("name", "Synthetic Person"),
        ("target", 1),
        ("salary", 50000),
    ],
)
def test_unexpected_fields_rejected(sample, field, value):

    sample[field] = value

    with pytest.raises(ValidationError):
        PredictionInput.model_validate(sample)


@pytest.mark.parametrize(
    "count",
    [1, 10, 50, 100],
)
def test_valid_batch_sizes(sample, count):

    batch = BatchPredictionInput.model_validate({
        "records": [sample.copy() for _ in range(count)]
    })

    assert len(batch.records) == count

    assert all(
        isinstance(record, PredictionInput)
        for record in batch.records
    )


def test_empty_batch_rejected():

    with pytest.raises(ValidationError):
        BatchPredictionInput.model_validate({
            "records": []
        })


def test_oversized_batch_rejected(sample):

    with pytest.raises(ValidationError):
        BatchPredictionInput.model_validate({
            "records": [sample.copy() for _ in range(101)]
        })


def test_invalid_record_rejects_batch(sample):

    invalid = sample.copy()

    invalid["job_age_days"] = -1

    with pytest.raises(ValidationError):
        BatchPredictionInput.model_validate({
            "records": [sample, invalid]
        })


def test_default_governance():

    governance = GovernanceMetadata().model_dump()

    assert governance["deployment_approved"] is False

    assert governance["deployment_decision"] == "NO-GO"

    assert governance["automated_hiring_allowed"] is False
