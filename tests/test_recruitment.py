"""Automated tests for SmartRecruit AI recruitment features."""

import pytest

from src.recruitment.talent_analysis import (
    filter_documentary_results,
    build_executive_summary,
)
from src.recruitment.report import generate_candidate_report
from src.recruitment.interview_copilot import (
    validate_interview,
    generate_interview,
)


REQUIREMENTS = [
    "Python", "SQL", "PySpark", "AWS", "Docker",
    "Kubernetes", "ETL", "Git", "Airflow", "Terraform",
]


def make_profile(matches):

    return {
        "candidate_id": "candidate-demo",
        "document_id": "document-demo",
        "display_name": "Perfil ficticio",
        "professional_area": "Data Engineering",
        "filename": "cv_demo.pdf",
        "requirements": [
            {
                "requirement": name,
                "priority": "obligatorio",
                "references": [
                    {
                        "term": name,
                        "page": 1,
                        "excerpt": f"Proyecto de demostracion con {name}",
                        "classification": "experiencia_documentada",
                    }
                ] if index < matches else [],
            }
            for index, name in enumerate(REQUIREMENTS)
        ],
    }


def filtered_profile(matches=7):

    return filter_documentary_results(
        {"results": [make_profile(matches)]},
        REQUIREMENTS,
        minimum_coverage=70,
    )[0]


@pytest.mark.parametrize(
    "matches, expected",
    [
        (10, True),
        (9, True),
        (8, True),
        (7, True),
        (6, False),
        (3, False),
        (0, False),
    ],
)
def test_documentary_threshold(matches, expected):

    results = filter_documentary_results(
        {"results": [make_profile(matches)]},
        REQUIREMENTS,
        minimum_coverage=70,
    )

    assert bool(results) is expected


def test_default_threshold():

    results = filter_documentary_results(
        {"results": [make_profile(7), make_profile(6)]},
        REQUIREMENTS,
    )

    assert len(results) == 1
    assert results[0]["documentary_coverage"] == 70


def test_configurable_threshold():

    results = filter_documentary_results(
        {"results": [make_profile(5)]},
        REQUIREMENTS,
        minimum_coverage=50,
    )

    assert len(results) == 1
    assert results[0]["documentary_coverage"] == 50


def test_full_coverage_threshold():

    results = filter_documentary_results(
        {"results": [make_profile(9), make_profile(10)]},
        REQUIREMENTS,
        minimum_coverage=100,
    )

    assert len(results) == 1
    assert results[0]["documentary_coverage"] == 100


@pytest.mark.parametrize("threshold", [-1, 101])
def test_invalid_threshold(threshold):

    with pytest.raises(ValueError):

        filter_documentary_results(
            {"results": []},
            REQUIREMENTS,
            minimum_coverage=threshold,
        )


def test_pending_requirements():

    profile = filtered_profile()

    assert profile["matched_count"] == 7
    assert profile["selected_count"] == 10

    assert set(profile["pending_requirements"]) == {
        "Git", "Airflow", "Terraform",
    }


def test_empty_talent_pool():

    assert filter_documentary_results(
        {"results": []},
        REQUIREMENTS,
    ) == []


def test_no_selected_requirements():

    results = filter_documentary_results(
        {"results": [make_profile(0)]},
        [],
    )

    assert len(results) == 1
    assert results[0]["documentary_coverage"] is None


def test_duplicate_requirements():

    results = filter_documentary_results(
        {"results": [make_profile(7)]},
        REQUIREMENTS + ["Python", "SQL"],
    )

    assert results[0]["selected_count"] == 10
    assert results[0]["documentary_coverage"] == 70


def test_executive_summary():

    summary = build_executive_summary(
        {"title": "Data Engineer"},
        filtered_profile(),
    )

    assert "Data Engineer" in summary
    assert "70.0%" in summary
    assert "Python" in summary
    assert "Terraform" in summary
    assert "Perfil ficticio" in summary


def test_executive_summary_human_review():

    summary = build_executive_summary(
        {"title": "Data Engineer"},
        filtered_profile(),
    )

    assert "no acredita" in summary.lower()


def test_pdf_generation_without_interview():

    result = generate_candidate_report(
        analysis={"title": "Data Engineer"},
        profile=filtered_profile(),
        summary="Resumen documental de demostracion.",
    )

    assert isinstance(result, bytes)
    assert result.startswith(b"%PDF-")
    assert result.rstrip().endswith(b"%%EOF")


def make_interview():

    return {
        "documentary_summary": "Resumen ficticio de demostracion.",
        "questions": [
            {
                "requirement": "Python",
                "question": f"Pregunta tecnica {index}",
                "reason": "Verificar conocimientos",
                "document_reference": "Pagina 1",
                "recruiter_explanation": "Explicacion tecnica",
                "technical_concepts": ["Python", "ETL"],
                "follow_up": "Describe un ejemplo",
            }
            for index in range(6)
        ],
    }


def test_valid_interview():

    assert validate_interview(make_interview()) is True


def test_pdf_generation_with_interview():

    interview = make_interview()

    result = generate_candidate_report(
        analysis={"title": "Data Engineer"},
        profile=filtered_profile(),
        summary=interview["documentary_summary"],
        interview=interview,
    )

    assert isinstance(result, bytes)
    assert result.startswith(b"%PDF-")
    assert result.rstrip().endswith(b"%%EOF")


@pytest.mark.parametrize(
    "invalid_response",
    [
        None,
        {},
        [],
        {"documentary_summary": ""},
        {
            "documentary_summary": "Resumen",
            "questions": [],
        },
    ],
)
def test_invalid_ai_response(invalid_response):

    with pytest.raises(ValueError):
        validate_interview(invalid_response)


def test_missing_interview_field():

    interview = make_interview()

    del interview["questions"][0]["question"]

    with pytest.raises(ValueError):
        validate_interview(interview)


def test_invalid_technical_concepts():

    interview = make_interview()

    interview["questions"][0]["technical_concepts"] = []

    with pytest.raises(ValueError):
        validate_interview(interview)


def test_synthetic_consent_required():

    with pytest.raises(ValueError, match="ficticios"):

        generate_interview(
            analysis={},
            profile={},
            synthetic_confirmed=False,
        )

# Integration tests

import json
from io import BytesIO
from types import SimpleNamespace

from reportlab.pdfgen import canvas

from src.recruitment import interview_copilot
from src.recruitment.talent_pool import (
    register_candidate,
    list_candidates,
    list_documents,
    load_document,
    search_documents,
    delete_candidate,
)


def make_resume_pdf():

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer)

    pdf.drawString(
        50, 780,
        "Perfil ficticio de Data Engineering"
    )

    pdf.drawString(
        50, 750,
        "Experiencia de demostracion con Python, SQL y AWS."
    )

    pdf.drawString(
        50, 720,
        "Desarrollo de procesos ETL y pipelines de datos."
    )

    pdf.save()

    return buffer.getvalue()


@pytest.fixture
def stored_candidate(tmp_path):

    db_path = tmp_path / "test_talent.sqlite"

    content = make_resume_pdf()

    result = register_candidate(
        filename="cv_demo.pdf",
        content=content,
        display_name="Candidato ficticio",
        professional_area="Data Engineering",
        db_path=db_path,
    )

    return db_path, content, result


def test_candidate_registration(stored_candidate):

    db_path, content, result = stored_candidate

    assert result["created"] is True

    candidates = list_candidates(db_path=db_path)

    assert len(candidates) == 1
    assert candidates[0]["display_name"] == "Candidato ficticio"
    assert candidates[0]["document_count"] == 1


def test_duplicate_resume_detection(stored_candidate):

    db_path, content, original = stored_candidate

    duplicate = register_candidate(
        filename="cv_demo.pdf",
        content=content,
        db_path=db_path,
    )

    assert duplicate["created"] is False
    assert duplicate["candidate_id"] == original["candidate_id"]
    assert duplicate["document_id"] == original["document_id"]

    assert len(list_candidates(db_path=db_path)) == 1
    assert len(list_documents(db_path=db_path)) == 1


def test_duplicate_with_different_filename(stored_candidate):

    db_path, content, original = stored_candidate

    duplicate = register_candidate(
        filename="otro_nombre.pdf",
        content=content,
        db_path=db_path,
    )

    assert duplicate["created"] is False
    assert duplicate["document_id"] == original["document_id"]


def test_document_recovery(stored_candidate):

    db_path, content, result = stored_candidate

    document = load_document(
        result["document_id"],
        db_path=db_path,
    )

    assert document.filename == "cv_demo.pdf"
    assert len(document.pages) == 1
    assert "Python" in document.pages[0].text


def test_document_search(stored_candidate):

    db_path, content, result = stored_candidate

    matches = search_documents(
        "python",
        db_path=db_path,
    )

    assert len(matches) == 1
    assert matches[0]["document_id"] == result["document_id"]


def test_document_search_without_results(stored_candidate):

    db_path, content, result = stored_candidate

    assert search_documents(
        "TecnologiaInexistente",
        db_path=db_path,
    ) == []


def test_candidate_deletion(stored_candidate):

    db_path, content, result = stored_candidate

    assert delete_candidate(
        result["candidate_id"],
        db_path=db_path,
    ) is True

    assert list_candidates(db_path=db_path) == []
    assert list_documents(db_path=db_path) == []
    assert search_documents("Python", db_path=db_path) == []

    with pytest.raises(ValueError):

        load_document(
            result["document_id"],
            db_path=db_path,
        )


def make_job_analysis():

    return {
        "title": "Data Engineer",
        "requirements": [
            {"name": "Python"},
            {"name": "SQL"},
        ],
        "responsibilities": ["Desarrollar pipelines ETL"],
        "glossary": [],
    }


def mock_gemini(monkeypatch, response_text):

    def generate_content(**kwargs):

        return SimpleNamespace(text=response_text)

    client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=generate_content
        )
    )

    monkeypatch.setattr(
        interview_copilot.genai,
        "Client",
        lambda **kwargs: client,
    )


def test_gemini_integration_simulated(monkeypatch):

    expected = make_interview()

    mock_gemini(
        monkeypatch,
        json.dumps(expected),
    )

    result = generate_interview(
        analysis=make_job_analysis(),
        profile=filtered_profile(),
        api_key="fake-test-key",
        synthetic_confirmed=True,
    )

    assert result == expected
    assert len(result["questions"]) == 6


def test_gemini_empty_response(monkeypatch):

    mock_gemini(monkeypatch, "")

    with pytest.raises(ValueError, match="contenido"):

        generate_interview(
            analysis=make_job_analysis(),
            profile=filtered_profile(),
            api_key="fake-test-key",
            synthetic_confirmed=True,
        )


def test_gemini_invalid_json(monkeypatch):

    mock_gemini(monkeypatch, "Respuesta no valida")

    with pytest.raises(json.JSONDecodeError):

        generate_interview(
            analysis=make_job_analysis(),
            profile=filtered_profile(),
            api_key="fake-test-key",
            synthetic_confirmed=True,
        )

# PDF content and document validation tests

from pypdf import PdfReader, PdfWriter

from src.recruitment.pdf_reader import (
    read_resume,
    MAX_FILE_SIZE,
    MAX_PAGES,
)


def extract_report_text(content):

    reader = PdfReader(BytesIO(content))

    return " ".join(
        " ".join(
            page.extract_text() or ""
            for page in reader.pages
        ).split()
    )


@pytest.fixture
def complete_report():

    interview = make_interview()

    return generate_candidate_report(
        analysis={"title": "Data Engineer"},
        profile=filtered_profile(),
        summary=interview["documentary_summary"],
        interview=interview,
    )


def test_pdf_identification_content(complete_report):

    text = extract_report_text(complete_report)

    assert "SmartRecruit AI" in text
    assert "Data Engineer" in text
    assert "Perfil ficticio" in text
    assert "cv_demo.pdf" in text


def test_pdf_documentary_coverage_content(complete_report):

    text = extract_report_text(complete_report)

    assert "70.0%" in text
    assert "7 de 10" in text


def test_pdf_evidence_content(complete_report):

    text = extract_report_text(complete_report)

    assert "Pagina 1" in text
    assert "Proyecto de demostracion con Python" in text
    assert "Requisitos pendientes" in text
    assert "Terraform" in text


def test_pdf_interview_content(complete_report):

    text = extract_report_text(complete_report)

    assert "Entrevista personalizada" in text
    assert "Pregunta tecnica 0" in text
    assert "Pregunta tecnica 5" in text
    assert "Describe un ejemplo" in text


def test_pdf_human_supervision_content(complete_report):

    text = extract_report_text(complete_report)

    assert "Supervision humana y limitaciones" in text
    assert "perfiles ficticios" in text
    assert "decision automatizada" in text


def test_pdf_without_interview_content():

    content = generate_candidate_report(
        analysis={"title": "Data Engineer"},
        profile=filtered_profile(),
        summary="Resumen documental.",
    )

    text = extract_report_text(content)

    assert (
        "La entrevista personalizada todavia "
        "no ha sido generada."
    ) in text


def test_resume_invalid_extension():

    with pytest.raises(ValueError, match="Solo se admiten"):

        read_resume(
            "documento.txt",
            b"Contenido ficticio",
        )


def test_resume_empty_file():

    with pytest.raises(ValueError, match="vacio"):

        read_resume("cv.pdf", b"")


def test_resume_file_size_limit():

    content = b"x" * (MAX_FILE_SIZE + 1)

    with pytest.raises(ValueError, match="10 MB"):

        read_resume("cv.pdf", content)


def test_resume_page_limit():

    writer = PdfWriter()

    for _ in range(MAX_PAGES + 1):

        writer.add_blank_page(
            width=595,
            height=842,
        )

    buffer = BytesIO()
    writer.write(buffer)

    with pytest.raises(ValueError, match="20 paginas"):

        read_resume("cv.pdf", buffer.getvalue())


def test_resume_encrypted_pdf():

    writer = PdfWriter()

    writer.add_blank_page(
        width=595,
        height=842,
    )

    writer.encrypt("demo-password")

    buffer = BytesIO()
    writer.write(buffer)

    with pytest.raises(ValueError, match="protegidos"):

        read_resume("cv.pdf", buffer.getvalue())


def test_resume_without_extractable_text():

    writer = PdfWriter()

    writer.add_blank_page(
        width=595,
        height=842,
    )

    buffer = BytesIO()
    writer.write(buffer)

    with pytest.raises(ValueError, match="texto extraible"):

        read_resume("cv.pdf", buffer.getvalue())
