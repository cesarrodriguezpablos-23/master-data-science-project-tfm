import json
import os
import re
import unicodedata

from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.recruitment.prompts import JOB_ANALYSIS_PROMPT

from src.recruitment.llm_client import (
    RequestBudget,
    build_http_options,
    generate_content,
)

from src.paths import resolve_workspace


SYSTEM_PROMPT = JOB_ANALYSIS_PROMPT


def normalize_quote(text):

    text = unicodedata.normalize("NFC", text)

    translations = {
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2013": "-",
        "\u2014": "-",
        "\u200b": "",
        "\ufeff": "",
    }

    for original, replacement in translations.items():
        text = text.replace(original, replacement)

    text = re.sub(
        r"\*\*(?=\S)(.+?)(?<=\S)\*\*",
        r"\1",
        text,
    )

    text = re.sub(
        r"__(?=\S)(.+?)(?<=\S)__",
        r"\1",
        text,
    )

    text = re.sub(
        r"`([^`\n]+)`",
        r"\1",
        text,
    )

    text = re.sub(
        r"(?m)^\s{0,3}#{1,6}\s+",
        "",
        text,
    )

    text = re.sub(
        r"(?m)^[ \t]*[-*\u2022][ \t]+",
        "",
        text,
    )

    return " ".join(text.casefold().split())


def analyze_job(description, api_key=None):

    description = description.strip()

    if not 30 <= len(description) <= 20000:
        raise ValueError(
            "La oferta debe tener entre 30 y 20000 caracteres."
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
        raise ValueError("No hay una API key configurada.")

    client = genai.Client(
        api_key=key,
        http_options=build_http_options(),
    )

    model = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash",
    )

    budget = RequestBudget(limit=6)

    feedback = ""

    for attempt in range(3):

        response = generate_content(
            client,
            operation="analyze_job",
            budget=budget,
            model=model,
            contents=description,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT + feedback,
                response_mime_type="application/json",
                temperature=0.1 if attempt == 0 else 0.0,
            ),
        )

        try:

            if not response.text:
                raise ValueError(
                    "Gemini no ha devuelto contenido."
                )

            result = json.loads(response.text)

            validate_analysis(result, description)

            return result

        except ValueError as error:

            if attempt == 2:
                raise ValueError(
                    "No se pudo validar el analisis "
                    "despues de tres intentos: "
                    + str(error)
                ) from error

            feedback = (
                "\\nLa respuesta anterior no supero "
                "la validacion. Genera nuevamente el JSON. "
                "Copia las citas literalmente de la oferta. "
                "Error de validacion: "
                + str(error)
            )


def validate_analysis(result, description):

    if not isinstance(result, dict):
        raise ValueError("Formato de respuesta incorrecto.")

    text_fields = [
        "title",
        "executive_summary",
        "plain_explanation",
    ]

    for field in text_fields:

        value = result.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Campo incorrecto: {field}")

    list_fields = [
        "responsibilities",
        "requirements",
        "glossary",
        "clarification_questions",
    ]

    for field in list_fields:

        if not isinstance(result.get(field), list):
            raise ValueError(f"Campo incorrecto: {field}")

    for field in ["responsibilities", "clarification_questions"]:

        if not all(
            isinstance(item, str) and item.strip()
            for item in result[field]
        ):
            raise ValueError(f"Contenido incorrecto: {field}")

    if len(result["requirements"]) > 25:
        raise ValueError("Demasiados requisitos.")

    if len(result["glossary"]) > 25:
        raise ValueError("Demasiados conceptos tecnicos.")

    allowed_priorities = {
        "obligatorio",
        "deseable",
        "no especificado",
    }

    normalized_description = normalize_quote(description)

    for requirement in result["requirements"]:

        if not isinstance(requirement, dict):
            raise ValueError("Requisito incorrecto.")

        for field in ["name", "explanation", "source_quote"]:

            value = requirement.get(field)

            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Requisito incorrecto: {field}")

        if requirement.get("priority") not in allowed_priorities:
            raise ValueError("Prioridad incorrecta.")

        terms = requirement.get("search_terms")

        if not isinstance(terms, list) or not terms:
            raise ValueError("Terminos de busqueda incorrectos.")

        if not all(
            isinstance(term, str) and term.strip()
            for term in terms
        ):
            raise ValueError("Termino de busqueda incorrecto.")

        quote = normalize_quote(
            requirement["source_quote"]
        )

        if not quote or quote not in normalized_description:
            raise ValueError(
                "Cita no localizada para el requisito: "
                + requirement["name"]
                + " | Cita: "
                + requirement["source_quote"]
            )

    for concept in result["glossary"]:

        if not isinstance(concept, dict):
            raise ValueError("Concepto tecnico incorrecto.")

        for field in ["term", "definition", "example", "purpose"]:

            value = concept.get(field)

            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Concepto incorrecto: {field}")

    return True
