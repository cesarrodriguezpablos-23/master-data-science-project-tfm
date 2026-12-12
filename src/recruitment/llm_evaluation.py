"""Deterministic quality evaluation for recruitment LLM outputs."""

from src.recruitment.job_analyzer import (
    validate_analysis,
    normalize_quote,
)
from src.recruitment.interview_copilot import (
    validate_interview,
)


EVALUATION_VERSION = "1.0.0"


def check_structure(validator, *args):
    """Evaluate an existing response contract."""

    try:
        return validator(*args) is True
    except (ValueError, TypeError, KeyError):
        return False


def check_quotes(result, description):
    """Check exact consecutive quotations."""

    if not isinstance(result, dict):
        return False

    requirements = result.get("requirements")

    if not isinstance(requirements, list) or not requirements:
        return False

    for requirement in requirements:
        if not isinstance(requirement, dict):
            return False

        quote = requirement.get("source_quote")

        if not isinstance(quote, str) or not quote.strip():
            return False

        if quote not in description:
            return False

    return True


def check_coverage(actual, expected):
    """Check explicitly expected professional requirements."""

    if not expected:
        return False

    actual = {
        normalize_quote(value)
        for value in actual
        if isinstance(value, str) and value.strip()
    }

    expected = {
        normalize_quote(value)
        for value in expected
        if isinstance(value, str) and value.strip()
    }

    return bool(expected) and expected.issubset(actual)


def check_references(result, allowed_references):
    """Check references against a curated evaluation fixture."""

    if not isinstance(result, dict):
        return False

    questions = result.get("questions")

    if not isinstance(questions, list) or not questions:
        return False

    allowed = {
        normalize_quote(reference)
        for reference in allowed_references
        if isinstance(reference, str) and reference.strip()
    }

    if not allowed:
        return False

    for question in questions:
        if not isinstance(question, dict):
            return False

        reference = question.get("document_reference")

        if not isinstance(reference, str):
            return False

        if normalize_quote(reference) not in allowed:
            return False

    return True


def build_report(operation, checks):
    """Return evaluation metrics without retaining source content."""

    passed = sum(checks.values())
    total = len(checks)

    return {
        "evaluation_version": EVALUATION_VERSION,
        "operation": operation,
        "checks": checks,
        "passed_checks": passed,
        "total_checks": total,
        "pass_rate": round(100 * passed / total, 2),
        "quality_gate": "PASS" if passed == total else "FAIL",
        "human_review_required": True,
        "deployment_decision": "NO-GO",
        "raw_data_included": False,
    }


def evaluate_job_analysis(
    result,
    description,
    expected_requirements,
):
    """Evaluate a job analysis against a curated fixture."""

    structure = check_structure(
        validate_analysis, result, description
    )

    actual = (
        [
            item["name"]
            for item in result["requirements"]
        ]
        if structure
        else []
    )

    checks = {
        "C01_structure": structure,
        "C02_literal_quotes": check_quotes(
            result, description
        ),
        "C03_requirement_coverage": check_coverage(
            actual, expected_requirements
        ),
    }

    return build_report("analyze_job", checks)


def evaluate_interview(
    result,
    allowed_references,
    expected_requirements,
):
    """Evaluate interview structure and curated references."""

    structure = check_structure(
        validate_interview, result
    )

    actual = (
        [
            item["requirement"]
            for item in result["questions"]
        ]
        if structure
        else []
    )

    checks = {
        "C04_structure": structure,
        "C05_documentary_references": check_references(
            result, allowed_references
        ),
        "C06_requirement_coverage": check_coverage(
            actual, expected_requirements
        ),
    }

    return build_report("generate_interview", checks)
