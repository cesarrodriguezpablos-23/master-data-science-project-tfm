import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.recruitment.prompts import INTERVIEW_PROMPT

from src.recruitment.llm_client import (
    build_http_options,
    generate_content,
)

from src.paths import resolve_workspace


SYSTEM_PROMPT = INTERVIEW_PROMPT


def validate_interview(result):

    if not isinstance(result, dict):
        raise ValueError("Respuesta incorrecta.")

    summary = result.get("documentary_summary")

    if not isinstance(summary, str) or not summary.strip():
        raise ValueError("Resumen documental incorrecto.")

    questions = result.get("questions")

    if not isinstance(questions, list):
        raise ValueError("Preguntas incorrectas.")

    if not 6 <= len(questions) <= 10:
        raise ValueError("Numero de preguntas incorrecto.")

    fields = [
        "requirement",
        "question",
        "reason",
        "document_reference",
        "recruiter_explanation",
        "follow_up",
    ]

    for item in questions:

        if not isinstance(item, dict):
            raise ValueError("Pregunta incorrecta.")

        for field in fields:

            value = item.get(field)

            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Campo incorrecto: {field}")

        concepts = item.get("technical_concepts")

        if not isinstance(concepts, list) or not concepts:
            raise ValueError("Conceptos tecnicos incorrectos.")

        if not all(
            isinstance(concept, str) and concept.strip()
            for concept in concepts
        ):
            raise ValueError("Concepto tecnico incorrecto.")

    return True


def generate_interview(
    analysis,
    profile,
    api_key=None,
    synthetic_confirmed=False,
):

    if not synthetic_confirmed:
        raise ValueError(
            "Utiliza exclusivamente perfiles ficticios."
        )

    load_dotenv(
        dotenv_path=resolve_workspace() / ".env",
        encoding="utf-8-sig",
    )

    key = (
        api_key
        or os.getenv("GEMINI_API_KEY")
        or os.getenv("GOOGLE_API_KEY")
    )

    if not key:
        raise ValueError("No hay API key configurada.")

    client = genai.Client(
        api_key=key,
        http_options=build_http_options(),
    )

    model = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash",
    )

    payload = {
        "vacancy": analysis["title"],
        "job_requirements": analysis["requirements"],
        "responsibilities": analysis["responsibilities"],
        "glossary": analysis["glossary"],
        "documentary_evidence": profile["requirements"],
    }

    response = generate_content(
        client,
        operation="generate_interview",
        model=model,
        contents=json.dumps(
            payload,
            ensure_ascii=False,
        ),
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            temperature=0.2,
        ),
    )

    if not response.text:
        raise ValueError("Gemini no ha devuelto contenido.")

    result = json.loads(response.text)

    validate_interview(result)

    return result
