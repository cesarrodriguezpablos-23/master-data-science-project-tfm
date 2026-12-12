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
                    "classification": item.classification,
                })

            requirements.append({
                "requirement": requirement["name"],
                "priority": requirement["priority"],
                "source_quote": requirement["source_quote"],
                "status": (
                    "referencias_localizadas"
                    if any(
                        ref["classification"] in (
                            "experiencia_documentada",
                            "competencia_declarada",
                        )
                        for ref in references
                    )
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
            if any(
                ref.get("classification") in (
                    "experiencia_documentada",
                    "competencia_declarada",
                )
                for ref in item["references"]
            )
        }

        contextualized = {
            item["requirement"]
            for item in profile["requirements"]
            if any(
                ref.get("classification") == "experiencia_documentada"
                for ref in item["references"]
            )
        }

        matched = selected.intersection(referenced)
        confirmed = selected.intersection(contextualized)
        pending = selected.difference(matched)
        mentions_only = matched.difference(confirmed)
        missing = selected.difference(referenced)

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
            "contextualized_coverage": (
                round(100 * len(confirmed) / len(selected), 2)
                if selected else None
            ),
            "contextualized_requirements": sorted(confirmed),
            "contextualized_count": len(confirmed),
            "mentions_only_requirements": sorted(mentions_only),
            "missing_requirements": sorted(missing),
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
    contextual = profile.get("contextualized_coverage")
    experienced = profile.get("contextualized_requirements", [])
    declared = profile.get("mentions_only_requirements", [])

    paragraphs = [
        f"Perfil: {profile['display_name']}.",
        f"Vacante analizada: {analysis['title']}.",
    ]

    if coverage is not None:
        paragraphs.append(
            f"El documento presenta una coincidencia "
            f"del {coverage:.1f}% con los requisitos "
            f"seleccionados en la oferta, considerando "
            f"competencias declaradas y referencias "
            f"con contexto de experiencia."
        )

    if contextual is not None:
        paragraphs.append(
            f"Cobertura con contexto de experiencia: "
            f"{contextual:.1f}%."
        )

    if matched:
        paragraphs.append(
            "Requisitos con referencias documentales: "
            + ", ".join(matched)
            + "."
        )

    if experienced:
        paragraphs.append(
            "Requisitos asociados a actividades profesionales "
            "descritas en el CV: "
            + ", ".join(experienced)
            + "."
        )

    if declared:
        paragraphs.append(
            "Competencias declaradas sin contexto de "
            "experiencia localizado: "
            + ", ".join(declared)
            + ". Se recomienda verificar su nivel de dominio."
        )

    if pending:
        paragraphs.append(
            "Durante la entrevista se recomienda verificar: "
            + ", ".join(pending)
            + ". Estos requisitos carecen de referencias "
            "positivas o contienen menciones no acreditadas."
        )
    elif matched:
        paragraphs.append(
            "Todos los requisitos seleccionados cuentan "
            "con alguna referencia documental positiva."
        )

    paragraphs.append(
        "Las referencias deben contrastarse con el CV "
        "original y la entrevista profesional. "
        "La coincidencia documental no acredita por si "
        "sola conocimientos ni experiencia. "
        "La clasificacion es orientativa y puede contener errores."
    )

    return "\n\n".join(paragraphs)
