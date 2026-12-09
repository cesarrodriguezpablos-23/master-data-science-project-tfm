from src.recruitment.database import DB_PATH
from src.recruitment.talent_pool import (
    list_documents,
    load_document,
)
from src.recruitment.evidence import (
    find_evidence,
)


def analyze_talent_pool(analysis, db_path=DB_PATH):

    documents = list_documents(db_path)

    results = []

    for record in documents:

        document = load_document(
            record["document_id"],
            db_path,
        )

        requirements = []

        for requirement in analysis["requirements"]:

            terms = list(dict.fromkeys(
                requirement["search_terms"]
            ))

            evidence = find_evidence(
                document,
                terms,
            )

            references = []

            for item in evidence:

                references.append({
                    "term": item.requirement,
                    "page": item.page,
                    "excerpt": item.excerpt,
                })

            requirements.append({
                "requirement": requirement["name"],
                "priority": requirement["priority"],
                "source_quote": requirement["source_quote"],
                "status": (
                    "referencias_localizadas"
                    if references
                    else "pendiente_de_verificar"
                ),
                "references": references,
            })

        results.append({
            "candidate_id": record["candidate_id"],
            "document_id": record["document_id"],
            "display_name": record["display_name"],
            "professional_area": record["professional_area"],
            "filename": record["filename"],
            "requirements": requirements,
        })

    return {
        "vacancy": analysis["title"],
        "documents_consulted": len(documents),
        "profiles_consulted": len({
            item["candidate_id"]
            for item in results
        }),
        "results": results,
        "method": "documentary_evidence",
        "limitations": [
            "Una mencion textual no acredita una competencia.",
            "La ausencia de menciones no demuestra falta de experiencia.",
            "Los sinonimos requieren revision humana.",
            "No se realizan puntuaciones de idoneidad.",
            "La valoracion corresponde al reclutador.",
        ],
    }

def filter_documentary_results(
    talent,
    selected_requirements,
    minimum_coverage=70,
):
    """Filter profiles by documentary coverage for human review."""

    if not 0 <= minimum_coverage <= 100:
        raise ValueError("El umbral debe estar entre 0 y 100.")

    selected = set(selected_requirements)
    results = []

    for profile in talent["results"]:

        referenced = {
            item["requirement"]
            for item in profile["requirements"]
            if item["references"]
        }

        matched = selected.intersection(referenced)
        pending = selected.difference(referenced)

        coverage = (
            100 * len(matched) / len(selected)
            if selected
            else 0.0
        )

        if selected and coverage < minimum_coverage:
            continue

        results.append({
            **profile,
            "documentary_coverage": (
                round(coverage, 2) if selected else None
            ),
            "matched_requirements": sorted(matched),
            "pending_requirements": sorted(pending),
            "matched_count": len(matched),
            "selected_count": len(selected),
        })

    return results


def build_executive_summary(analysis, profile):
    """Build a factual summary from documentary evidence."""

    matched = profile.get("matched_requirements", [])
    pending = profile.get("pending_requirements", [])
    coverage = profile.get("documentary_coverage")

    paragraphs = [
        f"Perfil: {profile['display_name']}.",
        f"Vacante analizada: {analysis['title']}.",
    ]

    if coverage is not None:
        paragraphs.append(
            f"El documento presenta una coincidencia "
            f"del {coverage:.1f}% con los requisitos "
            f"seleccionados en la oferta."
        )

    if matched:
        paragraphs.append(
            "Se han localizado referencias relacionadas "
            "con los siguientes requisitos: "
            + ", ".join(matched)
            + ". Estas referencias justifican una revision "
            "profesional mas detallada del perfil."
        )

    if pending:
        paragraphs.append(
            "Durante la entrevista se recomienda verificar: "
            + ", ".join(pending)
            + "."
        )
    elif matched:
        paragraphs.append(
            "Todos los requisitos seleccionados cuentan "
            "con alguna referencia documental."
        )

    paragraphs.append(
        "Las referencias deben contrastarse con el CV "
        "original y la entrevista profesional. "
        "La coincidencia documental no acredita por si "
        "sola conocimientos ni experiencia."
    )

    return "\n\n".join(paragraphs)
