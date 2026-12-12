"""Deterministic regression tests for LLM output evaluation."""

from copy import deepcopy

import pytest

from src.recruitment.llm_evaluation import (
    evaluate_job_analysis,
    evaluate_interview,
    check_quotes,
    check_references,
    check_coverage,
)


DESCRIPTION = "Se requiere Python y experiencia con SQL."

EXPECTED = ["Python", "SQL"]

REFERENCES = [
    "Pagina 1: Desarrollo de pipelines con Python.",
    "Sin evidencia documental.",
]


@pytest.fixture
def job_analysis():
    return {
        "title": "Data Engineer",
        "executive_summary": "Desarrollo de procesos de datos.",
        "plain_explanation": "Preparacion de datos.",
        "responsibilities": ["Procesar datos"],
        "requirements": [
            {
                "name": "Python",
                "priority": "obligatorio",
                "explanation": "Lenguaje de programacion.",
                "source_quote": "Se requiere Python",
                "search_terms": ["Python"],
            },
            {
                "name": "SQL",
                "priority": "obligatorio",
                "explanation": "Consultas de datos.",
                "source_quote": "experiencia con SQL",
                "search_terms": ["SQL"],
            },
        ],
        "glossary": [
            {
                "term": "Python",
                "definition": "Lenguaje de programacion.",
                "example": "Transformar datos.",
                "purpose": "Automatizar procesos.",
            }
        ],
        "clarification_questions": [
            "Que volumen de datos se procesa?"
        ],
    }


@pytest.fixture
def interview():
    questions = []

    for index in range(6):
        requirement = EXPECTED[index % 2]

        questions.append({
            "requirement": requirement,
            "question": f"Explica un ejemplo de {requirement}.",
            "reason": "Contrastar experiencia profesional.",
            "document_reference": REFERENCES[index % 2],
            "recruiter_explanation": "Verificar conocimientos.",
            "technical_concepts": [requirement],
            "follow_up": "Como comprobaste el resultado?",
        })

    return {
        "documentary_summary": "Perfil ficticio de evaluacion.",
        "questions": questions,
    }


def test_valid_job_analysis(job_analysis):
    report = evaluate_job_analysis(
        job_analysis, DESCRIPTION, EXPECTED
    )

    assert report["quality_gate"] == "PASS"
    assert report["passed_checks"] == 3
    assert report["pass_rate"] == 100
    assert report["deployment_decision"] == "NO-GO"
    assert report["human_review_required"] is True


def test_invented_quote(job_analysis):
    job_analysis["requirements"][0]["source_quote"] = (
        "Experiencia con Kubernetes"
    )

    report = evaluate_job_analysis(
        job_analysis, DESCRIPTION, EXPECTED
    )

    assert report["quality_gate"] == "FAIL"
    assert report["checks"]["C02_literal_quotes"] is False


def test_nonliteral_quote(job_analysis):
    job_analysis["requirements"][0]["source_quote"] = (
        "SE REQUIERE PYTHON"
    )

    report = evaluate_job_analysis(
        job_analysis, DESCRIPTION, EXPECTED
    )

    assert report["checks"]["C01_structure"] is True
    assert report["checks"]["C02_literal_quotes"] is False
    assert report["quality_gate"] == "FAIL"


def test_missing_requirement(job_analysis):
    job_analysis["requirements"].pop()

    report = evaluate_job_analysis(
        job_analysis, DESCRIPTION, EXPECTED
    )

    assert report["checks"]["C03_requirement_coverage"] is False
    assert report["quality_gate"] == "FAIL"


def test_invalid_job_structure(job_analysis):
    del job_analysis["title"]

    report = evaluate_job_analysis(
        job_analysis, DESCRIPTION, EXPECTED
    )

    assert report["checks"]["C01_structure"] is False
    assert report["quality_gate"] == "FAIL"


def test_valid_interview(interview):
    report = evaluate_interview(
        interview, REFERENCES, EXPECTED
    )

    assert report["quality_gate"] == "PASS"
    assert report["passed_checks"] == 3
    assert report["pass_rate"] == 100


def test_invented_reference(interview):
    interview["questions"][0]["document_reference"] = (
        "Pagina 9: Experiencia con Kubernetes."
    )

    report = evaluate_interview(
        interview, REFERENCES, EXPECTED
    )

    assert report["checks"]["C05_documentary_references"] is False
    assert report["quality_gate"] == "FAIL"


def test_combined_reference(interview):
    interview["questions"][0]["document_reference"] = (
        REFERENCES[0] + " " + REFERENCES[1]
    )

    report = evaluate_interview(
        interview, REFERENCES, EXPECTED
    )

    assert report["checks"]["C05_documentary_references"] is False


def test_missing_interview_requirement(interview):
    for question in interview["questions"]:
        question["requirement"] = "Python"

    report = evaluate_interview(
        interview, REFERENCES, EXPECTED
    )

    assert report["checks"]["C06_requirement_coverage"] is False
    assert report["quality_gate"] == "FAIL"


@pytest.mark.parametrize("count", [0, 5, 11])
def test_invalid_question_count(interview, count):
    original = deepcopy(interview["questions"])

    interview["questions"] = [
        deepcopy(original[index % 6])
        for index in range(count)
    ]

    report = evaluate_interview(
        interview, REFERENCES, EXPECTED
    )

    assert report["checks"]["C04_structure"] is False
    assert report["quality_gate"] == "FAIL"


@pytest.mark.parametrize(
    "result",
    [
        None,
        [],
        {},
        {"requirements": []},
        {"requirements": "Python"},
        {"requirements": [None]},
        {"requirements": [{}]},
        {"requirements": [{"source_quote": ""}]},
        {"requirements": [{"source_quote": 123}]},
    ],
)
def test_invalid_quote_inputs(result):
    assert check_quotes(result, DESCRIPTION) is False


@pytest.mark.parametrize(
    "result",
    [
        None,
        [],
        {},
        {"questions": []},
        {"questions": "Python"},
        {"questions": [None]},
        {"questions": [{}]},
        {"questions": [{"document_reference": 123}]},
    ],
)
def test_invalid_reference_inputs(result):
    assert check_references(result, REFERENCES) is False


def test_empty_allowed_references(interview):
    assert check_references(interview, []) is False


@pytest.mark.parametrize(
    "actual,expected,valid",
    [
        (["Python"], [], False),
        ([], ["Python"], False),
        (["PYTHON"], ["python"], True),
        (["Python", "SQL"], ["Python"], True),
        (["Python"], ["Python", "SQL"], False),
        ([None, 123, "Python"], ["Python"], True),
        (["Python"], [None, ""], False),
    ],
)
def test_requirement_coverage(actual, expected, valid):
    assert check_coverage(actual, expected) is valid


def test_evaluation_does_not_modify_inputs(job_analysis, interview):
    original_job = deepcopy(job_analysis)
    original_interview = deepcopy(interview)

    evaluate_job_analysis(
        job_analysis, DESCRIPTION, EXPECTED
    )

    evaluate_interview(
        interview, REFERENCES, EXPECTED
    )

    assert job_analysis == original_job
    assert interview == original_interview


def test_report_privacy(job_analysis):
    import json

    marker = "SYNTHETIC_PRIVATE_CONTENT"

    job_analysis["executive_summary"] = marker

    report = evaluate_job_analysis(
        job_analysis, DESCRIPTION, EXPECTED
    )

    assert marker not in json.dumps(report)
    assert report["raw_data_included"] is False
