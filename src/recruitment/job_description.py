import re
from dataclasses import dataclass


@dataclass(frozen=True)
class JobDescription:
    title: str
    requirements: tuple[str, ...]
    method: str


def extract_local(description: str) -> JobDescription:
    description = description.strip()

    if len(description) < 30:
        raise ValueError(
            "Introduce una descripcion de puesto mas completa."
        )

    if len(description) > 20000:
        raise ValueError(
            "La descripcion supera los 20000 caracteres."
        )

    lines = [
        line.strip()
        for line in description.splitlines()
        if line.strip()
    ]

    first_line = lines[0]

    title = (
        first_line[:150]
        if len(lines) > 1 and len(first_line) <= 150
        else "Vacante personalizada"
    )

    source = (
        "\n".join(lines[1:])
        if title != "Vacante personalizada"
        else description
    )

    sections = re.split(
        r"[\n;]+|(?<=[.!?])\s+",
        source,
    )

    requirements = []
    seen = set()

    for section in sections:
        section = re.sub(
            r"^\s*(?:[-*\u2022]|\d+[.)])\s*",
            "",
            section,
        ).strip()

        section = section.rstrip(".:")

        if len(section) < 3:
            continue

        key = section.casefold()

        if key not in seen:
            seen.add(key)
            requirements.append(section)

    if not requirements:
        raise ValueError(
            "No se han localizado fragmentos para revisar."
        )

    return JobDescription(
        title=title,
        requirements=tuple(requirements[:20]),
        method="local",
    )
