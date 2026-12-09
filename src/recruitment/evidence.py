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


def find_evidence(
    document: ResumeDocument,
    requirements: list[str],
) -> list[Evidence]:
    """Locate literal mentions without assessing suitability."""

    results = []

    for requirement in requirements:
        term = normalize(requirement)

        if not term:
            continue

        pattern = re.compile(
            r"(?<!\w)" + re.escape(term) + r"(?!\w)"
        )

        for page in document.pages:
            lines = [
                line.strip()
                for line in page.text.splitlines()
                if line.strip()
            ]

            for index, line in enumerate(lines):
                if pattern.search(normalize(line)):
                    start = max(0, index - 1)
                    end = min(len(lines), index + 2)

                    excerpt = " ".join(lines[start:end])

                    results.append(
                        Evidence(
                            requirement=requirement,
                            page=page.number,
                            excerpt=excerpt,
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
