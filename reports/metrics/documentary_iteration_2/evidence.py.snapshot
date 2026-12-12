"""Document evidence retrieval for human review."""

import re
import unicodedata
from dataclasses import dataclass

from src.recruitment.pdf_reader import ResumeDocument


@dataclass(frozen=True)
class Evidence:
    requirement: str
    page: int
    excerpt: str
    classification: str = "mencion_no_acreditada"


def normalize(text: str) -> str:
    """Normalize accents, case and whitespace."""

    text = unicodedata.normalize("NFKD", text)

    text = "".join(
        char for char in text
        if not unicodedata.combining(char)
    )

    return re.sub(r"\s+", " ", text.casefold()).strip()


def parse_requirements(text: str) -> list[str]:
    """Read one professional requirement per line."""

    requirements = []
    seen = set()

    for line in text.splitlines():
        requirement = line.strip()
        key = normalize(requirement)

        if requirement and key not in seen:
            requirements.append(requirement)
            seen.add(key)

    return requirements


TERM_ALIASES = {
    "aws": ("Amazon Web Services",),
    "kubernetes": ("K8s",),
    "etl": (
        "extraccion, transformacion y carga",
        "extraccion transformacion y carga",
        "extract transform load",
    ),
}


def evidence_pattern(term: str):
    alternatives = (
        term,
        *TERM_ALIASES.get(normalize(term), ()),
    )

    expressions = [
        re.escape(normalize(value))
        for value in alternatives
    ]

    return re.compile(
        r"(?<!\w)(?:" + "|".join(expressions) + r")(?!\w)"
    )


def find_evidence(
    document: ResumeDocument,
    requirements: list[str],
) -> list[Evidence]:
    """Locate and classify textual references for human review."""

    results = []

    for requirement in requirements:
        term = normalize(requirement)

        if not term:
            continue

        pattern = evidence_pattern(requirement)

        for page in document.pages:
            lines = [
                line.strip()
                for line in page.text.splitlines()
                if line.strip()
            ]

            for index, line in enumerate(lines):
                context = line

                if index + 1 < len(lines):
                    following = lines[index + 1]
                    continuation = normalize(following)

                    if (
                        not line.rstrip().endswith((".", "!", "?", ";"))
                        and (
                            line.endswith(",")
                            or continuation.startswith((
                                "pero ",
                                "aunque ",
                                "sin participacion",
                                "sin experiencia",
                            ))
                        )
                    ):
                        context = f"{line} {following}"

                if pattern.search(normalize(context)):
                    start = max(0, index - 1)
                    end = min(len(lines), index + 2)

                    excerpt = " ".join(lines[start:end])

                    results.append(
                        Evidence(
                            requirement=requirement,
                            page=page.number,
                            excerpt=excerpt,
                            classification=classify_evidence_context(
                                context, requirement
                            ),
                        )
                    )

    return results


def interview_questions(
    requirements: list[str],
) -> list[str]:
    """Prepare consistent questions for human interviews."""

    return [
        (
            f"Puedes describir un proyecto en el que "
            f"hayas utilizado {requirement}, explicando "
            f"tu responsabilidad y los resultados?"
        )
        for requirement in requirements
    ]


def classify_evidence_context(line: str, term: str) -> str:
    """Classify textual evidence for human review."""

    text = normalize(line)
    keyword = normalize(term)

    if not keyword:
        return "sin_evidencia"

    pattern = evidence_pattern(term)

    if not pattern.search(text):
        return "sin_evidencia"

    uncertain_patterns = (
        r"\bsin experiencia\b",
        r"\bno tengo experiencia\b",
        r"\bno he utilizado\b",
        r"\bno he trabajado\b",
        r"\bno conozco\b",
        r"\binteres\b",
        r"\baprender\b",
        r"\bfamiliaridad\b",
        r"\bnunca lo he utilizado\b",
        r"\bnunca la he utilizado\b",
        r"\bnunca he utilizado\b",
        r"\bnunca he usado\b",
        r"\botro departamento\b",
        r"\botro equipo\b",
        r"\bsin participacion personal\b",
        r"\bno participe\b",
        r"\bno intervine\b",
        r"\bno tengo experiencia profesional\b",
        r"\ben aprendizaje\b",
        r"\bactualmente aprendiendo\b",
        r"\bprincipiante\b",
        r"\binterested in\b",
        r"\bno experience\b",
        r"\blearning\b",
        r"\bwilling to learn\b",
    )

    if any(re.search(p, text) for p in uncertain_patterns):
        return "mencion_no_acreditada"

    experience_patterns = (
        r"\bdesarrollo\b",
        r"\bdesarrollado\b",
        r"\bdesarrolle\b",
        r"\bimplementacion\b",
        r"\bimplemente\b",
        r"\bautomatizacion\b",
        r"\bautomatice\b",
        r"\bmantenimiento\b",
        r"\bdiseno\b",
        r"\bdisene\b",
        r"\bconstruccion\b",
        r"\bconstrui\b",
        r"\butilizando\b",
        r"\bexperiencia profesional\b",
        r"\bdeveloped\b",
        r"\bimplemented\b",
        r"\bdesigned\b",
        r"\bbuilt\b",
        r"\bdeployed\b",
    )

    if any(re.search(p, text) for p in experience_patterns):
        return "experiencia_documentada"

    return "competencia_declarada"
