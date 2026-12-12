"""Professional PDF reports for human recruitment review."""

from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
)

from src.recruitment.evidence import (
    find_evidence,
    interview_questions,
)
from src.recruitment.pdf_reader import ResumeDocument


NAVY = colors.HexColor("#102238")
TEAL = colors.HexColor("#0D9488")

POSITIVE_CLASSIFICATIONS = {
    "experiencia_documentada",
    "competencia_declarada",
}

EVIDENCE_LABELS = {
    "experiencia_documentada": "Contexto de experiencia documentada",
    "competencia_declarada": "Competencia declarada en el CV",
    "mencion_no_acreditada": "Mencion no acreditada",
}


def evidence_label(classification):
    return EVIDENCE_LABELS.get(
        classification,
        "Clasificacion no disponible: requiere revision",
    )


def generate_report(
    vacancy: str,
    requirements: list[str],
    documents: list[ResumeDocument],
) -> bytes:
    """Generate an in-memory PDF for human review."""

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=42,
        leftMargin=42,
        topMargin=48,
        bottomMargin=48,
        title="SmartRecruit AI - Informe documental",
        author="SmartRecruit AI",
    )

    styles = getSampleStyleSheet()

    styles["Title"].textColor = NAVY
    styles["Heading1"].textColor = NAVY
    styles["Heading2"].textColor = TEAL
    styles["Normal"].leading = 15
    styles["Normal"].spaceAfter = 8

    story = []

    def add(text, style="Normal"):
        story.append(
            Paragraph(escape(str(text)), styles[style])
        )

    add("SmartRecruit AI", "Title")
    add("INFORME DE REVISION DOCUMENTAL", "Heading2")

    story.append(Spacer(1, 15))

    add(f"Vacante: {vacancy}", "Heading1")
    add(f"Fecha: {datetime.now():%d/%m/%Y %H:%M}")
    add(f"Documentos revisados: {len(documents)}")
    add(f"Requisitos introducidos: {len(requirements)}")

    add("1. Requisitos profesionales", "Heading1")

    for requirement in requirements:
        add(f"- {requirement}")

    add("2. Alcance y supervision humana", "Heading1")

    add(
        "Prototipo academico de asistencia documental. "
        "Las coincidencias textuales no acreditan competencias "
        "ni determinan la idoneidad de una persona."
    )

    add(
        "La ausencia de una mencion no implica ausencia "
        "de conocimientos o experiencia. No se generan "
        "puntuaciones, rankings ni decisiones de contratacion."
    )

    for index, document in enumerate(documents, start=1):

        story.append(PageBreak())

        add(
            f"3.{index}. Documento: {document.filename}",
            "Heading1",
        )

        add(f"Paginas procesadas: {document.page_count}")

        evidence = find_evidence(document, requirements)

        for requirement in requirements:

            add(requirement, "Heading2")

            matches = [
                item for item in evidence
                if item.requirement == requirement
            ]

            if matches:
                for item in matches:
                    add(
                        f"Pagina {item.page}: "
                        f"{item.excerpt}"
                    )

                    add(
                        f"Clasificacion: "
                        f"{evidence_label(item.classification)}"
                    )

                if not any(
                    item.classification in POSITIVE_CLASSIFICATIONS
                    for item in matches
                ):
                    add("Pendiente de verificacion profesional.")
            else:
                add(
                    "Sin mencion textual localizada. "
                    "Informacion pendiente de verificacion."
                )

    story.append(PageBreak())

    add("4. Guia de entrevista", "Heading1")

    for index, question in enumerate(
        interview_questions(requirements),
        start=1,
    ):
        add(f"{index}. {question}")

    add("5. Revision final", "Heading1")

    add(
        "El profesional de Recursos Humanos debe verificar "
        "las fuentes originales y contextualizar las "
        "evidencias antes de tomar cualquier decision."
    )

    add("Observaciones del responsable:")

    for _ in range(5):
        add("_" * 75)

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(TEAL)
        canvas.line(42, 38, A4[0] - 42, 38)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(NAVY)

        canvas.drawString(
            42,
            25,
            "SmartRecruit AI | Prototipo academico",
        )

        canvas.drawRightString(
            A4[0] - 42,
            25,
            f"Pagina {doc.page}",
        )

        canvas.restoreState()

    pdf.build(
        story,
        onFirstPage=footer,
        onLaterPages=footer,
    )

    return buffer.getvalue()

def generate_candidate_report(
    analysis,
    profile,
    summary,
    interview=None,
):
    """Generate an individual PDF for human recruitment review."""

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=42,
        leftMargin=42,
        topMargin=48,
        bottomMargin=48,
        title="SmartRecruit AI - Informe profesional",
        author="SmartRecruit AI",
    )

    styles = getSampleStyleSheet()

    styles["Title"].textColor = NAVY
    styles["Heading1"].textColor = NAVY
    styles["Heading2"].textColor = TEAL
    styles["Normal"].leading = 15
    styles["Normal"].spaceAfter = 8

    story = []

    def add(text, style="Normal"):
        content = escape(str(text)).replace("\n", "<br/>")
        story.append(Paragraph(content, styles[style]))

    add("SmartRecruit AI", "Title")
    add("INFORME PROFESIONAL INDIVIDUAL", "Heading2")

    story.append(Spacer(1, 15))

    add("01. Identificacion del perfil", "Heading1")

    add(f"Perfil: {profile['display_name']}")
    add(f"Vacante: {analysis['title']}")
    add(f"Documento: {profile['filename']}")
    add(f"Fecha: {datetime.now():%d/%m/%Y %H:%M}")

    add("02. Resumen ejecutivo", "Heading1")

    if interview:
        add("Informe generado mediante IA. Requiere revision humana.")
    else:
        add("Resumen documental automatico.")

    add(summary)

    add("03. Cobertura documental", "Heading1")

    coverage = profile.get("documentary_coverage")

    if coverage is not None:

        add(f"Cobertura documental: {coverage:.1f}%")

        contextual = profile.get("contextualized_coverage")

        if contextual is not None:
            add(
                f"Cobertura con contexto de experiencia: "
                f"{contextual:.1f}%"
            )

        declared = profile.get("mentions_only_requirements", [])

        if declared:
            add(
                "Competencias declaradas sin contexto "
                "de experiencia: " + ", ".join(declared)
            )

        add(
            f"Requisitos con referencias: "
            f"{profile['matched_count']} de "
            f"{profile['selected_count']}"
        )

    else:

        add("No se han seleccionado criterios de cobertura.")

    add(
        "La cobertura documental incluye competencias declaradas "
        "y referencias con contexto de experiencia. "
        "Las menciones no acreditadas no computan como positivas. "
        "Estos porcentajes no constituyen una puntuacion "
        "de idoneidad profesional."
    )

    add("04. Evidencias profesionales", "Heading1")

    for item in profile["requirements"]:

        add(item["requirement"], "Heading2")

        add(
            f"Prioridad en la oferta: "
            f"{item.get('priority', 'No especificada')}"
        )

        references = item.get("references", [])

        if references:

            for reference in references:

                add(
                    f"Pagina {reference['page']} | "
                    f"Termino: {reference['term']}"
                )

                add(reference["excerpt"])

                add(
                    "Clasificacion: "
                    + evidence_label(
                        reference.get("classification")
                    )
                )

            if not any(
                ref.get("classification") in POSITIVE_CLASSIFICATIONS
                for ref in references
            ):
                add("Pendiente de verificacion profesional.")

        else:

            add(
                "Sin referencia documental localizada. "
                "Pendiente de verificacion."
            )

    add("05. Requisitos pendientes", "Heading1")

    pending = [
        item["requirement"]
        for item in profile["requirements"]
        if not any(
            ref.get("classification") in POSITIVE_CLASSIFICATIONS
            for ref in item.get("references", [])
        )
    ]

    if pending:

        for requirement in pending:
            add(f"- {requirement}")

    else:

        add(
            "Todos los requisitos analizados cuentan "
            "con alguna referencia documental positiva. "
            "Su nivel de dominio debe verificarse."
        )

    story.append(PageBreak())

    add("06. Entrevista personalizada", "Heading1")

    if interview:

        for index, question in enumerate(
            interview["questions"],
            start=1,
        ):

            add(
                f"Pregunta {index}: "
                f"{question['requirement']}",
                "Heading2",
            )

            add(question["question"])

            add(f"Motivo: {question['reason']}")

            add(
                f"Referencia documental: "
                f"{question['document_reference']}"
            )

            add(
                f"Explicacion para el reclutador: "
                f"{question['recruiter_explanation']}"
            )

            add(
                "Conceptos tecnicos: "
                + ", ".join(question["technical_concepts"])
            )

            add(
                f"Pregunta adicional: "
                f"{question['follow_up']}"
            )

            story.append(Spacer(1, 10))

    else:

        add(
            "La entrevista personalizada todavia "
            "no ha sido generada."
        )

    add("07. Supervision humana y limitaciones", "Heading1")

    add(
        "SmartRecruit AI es un prototipo academico "
        "que utiliza exclusivamente perfiles ficticios."
    )

    add(
        "Las referencias documentales no acreditan "
        "por si solas competencias ni experiencia."
    )

    add(
        "La ausencia de referencias no implica "
        "ausencia de conocimientos."
    )

    add(
        "El contenido generado mediante IA debe "
        "contrastarse con los documentos originales."
    )

    add(
        "El informe no constituye una recomendacion "
        "de contratacion ni una decision automatizada."
    )

    add(
        "La clasificacion utiliza reglas heuristicas y puede "
        "interpretar incorrectamente negaciones, sinonimos "
        "o experiencias atribuidas a terceros."
    )

    add("Observaciones del responsable", "Heading2")

    for _ in range(5):
        add("_" * 75)

    def footer(canvas, doc):

        canvas.saveState()
        canvas.setStrokeColor(TEAL)
        canvas.line(42, 38, A4[0] - 42, 38)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(NAVY)

        canvas.drawString(
            42,
            25,
            "SmartRecruit AI | Informe confidencial de demostracion",
        )

        canvas.drawRightString(
            A4[0] - 42,
            25,
            f"Pagina {doc.page}",
        )

        canvas.restoreState()

    pdf.build(
        story,
        onFirstPage=footer,
        onLaterPages=footer,
    )

    return buffer.getvalue()
