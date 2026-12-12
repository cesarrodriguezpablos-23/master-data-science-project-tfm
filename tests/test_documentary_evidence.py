"""Regression tests for documentary evidence classification."""

import pytest

from src.recruitment.evidence import classify_evidence_context
from src.recruitment.talent_analysis import filter_documentary_results


@pytest.mark.parametrize(
    "text, term, expected",
    [
        (
            "Desarrollo de pipelines con Python.",
            "Python",
            "experiencia_documentada",
        ),
        (
            "Python, SQL, AWS.",
            "Python",
            "competencia_declarada",
        ),
        (
            "- PySpark",
            "PySpark",
            "competencia_declarada",
        ),
        (
            "Competencias profesionales: Docker.",
            "Docker",
            "competencia_declarada",
        ),
        (
            "Sin experiencia en AWS.",
            "AWS",
            "mencion_no_acreditada",
        ),
        (
            "Interes en aprender Docker.",
            "Docker",
            "mencion_no_acreditada",
        ),
        (
            "Desarrollo con Java.",
            "Python",
            "sin_evidencia",
        ),
    ],
)
def test_evidence_classification(text, term, expected):
    assert classify_evidence_context(text, term) == expected


REQUIREMENTS = [
    "Python", "SQL", "AWS", "PySpark", "Docker",
    "Airflow", "Git", "ETL", "Kubernetes", "Java",
]


@pytest.mark.parametrize(
    "count, expected",
    [
        (10, True),
        (8, True),
        (7, True),
        (6, False),
        (0, False),
    ],
)
def test_declared_skills_threshold(count, expected):
    profile = {
        "display_name": "Perfil ficticio",
        "requirements": [
            {
                "requirement": term,
                "references": [
                    {
                        "classification": (
                            "competencia_declarada"
                            if index < count
                            else "mencion_no_acreditada"
                        )
                    }
                ],
            }
            for index, term in enumerate(REQUIREMENTS)
        ],
    }

    results = filter_documentary_results(
        {"results": [profile]},
        REQUIREMENTS,
        minimum_coverage=70,
    )

    assert bool(results) is expected

    if expected:
        assert results[0]["documentary_coverage"] == count * 10
        assert results[0]["matched_count"] == count
        assert len(results[0]["pending_requirements"]) == 10 - count


def test_mixed_positive_evidence():
    profile = {
        "display_name": "Perfil mixto",
        "requirements": [
            {
                "requirement": "Python",
                "references": [
                    {"classification": "experiencia_documentada"}
                ],
            },
            {
                "requirement": "SQL",
                "references": [
                    {"classification": "competencia_declarada"}
                ],
            },
            {
                "requirement": "AWS",
                "references": [
                    {"classification": "mencion_no_acreditada"}
                ],
            },
            {
                "requirement": "Docker",
                "references": [],
            },
        ],
    }

    result = filter_documentary_results(
        {"results": [profile]},
        ["Python", "SQL", "AWS", "Docker"],
        minimum_coverage=50,
    )[0]

    assert result["documentary_coverage"] == 50
    assert result["contextualized_coverage"] == 25
    assert set(result["matched_requirements"]) == {"Python", "SQL"}
    assert set(result["pending_requirements"]) == {"AWS", "Docker"}


from src.recruitment.evidence import find_evidence
from src.recruitment.pdf_reader import DocumentPage, ResumeDocument


@pytest.mark.parametrize(
    "text, term, expected",
    [
        (
            "Competencias: SQL y Git.\nSin experiencia en AWS.",
            "SQL",
            "competencia_declarada",
        ),
        (
            "Competencias: SQL y Git.\nSin experiencia en AWS.",
            "Git",
            "competencia_declarada",
        ),
        (
            "Desarrollo con Python.\nSin experiencia en Kubernetes.",
            "Python",
            "experiencia_documentada",
        ),
        (
            "Implementacion en Amazon Web Services.",
            "AWS",
            "experiencia_documentada",
        ),
        (
            "Implementacion de servicios en K8s.",
            "Kubernetes",
            "experiencia_documentada",
        ),
        (
            "Automatizacion de procesos de extraccion,\ntransformacion y carga.",
            "ETL",
            "experiencia_documentada",
        ),
        (
            "SQL: conocimientos basicos.",
            "SQL",
            "competencia_declarada",
        ),
        (
            "Docker figura en los requisitos de mi puesto\npero nunca lo he utilizado.",
            "Docker",
            "mencion_no_acreditada",
        ),
        (
            "AWS era gestionado por otro departamento.",
            "AWS",
            "mencion_no_acreditada",
        ),
    ],
)
def test_contextual_documentary_retrieval(text, term, expected):
    document = ResumeDocument(
        filename="synthetic.pdf",
        pages=(DocumentPage(number=1, text=text),),
    )

    results = find_evidence(document, [term])

    assert results
    assert all(
        item.classification == expected
        for item in results
    )
    assert all(item.page == 1 for item in results)
