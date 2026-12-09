"""SmartRecruit AI - Recruitment assistant interface."""

import hashlib
import streamlit as st

from src.recruitment.ai_extractor import interpret_description

from src.recruitment.pdf_reader import read_resume
from src.recruitment.evidence import (
    parse_requirements,
    find_evidence,
    interview_questions,
)
from src.recruitment.report import generate_report


def render():

    st.markdown(
        """
        <div class="hero">
            <div class="brand-label">
                SMARTRECRUIT AI | RECRUITMENT ASSISTANT
            </div>
            <h1>Asistente inteligente de seleccion</h1>
            <p>
                Centraliza la revision documental,
                prepara entrevistas y genera informes
                profesionales desde un unico espacio.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.info(
        "Prototipo academico de asistencia documental. "
        "No genera rankings, puntuaciones ni decisiones "
        "automaticas de contratacion. Utiliza documentos ficticios."
    )


    st.subheader("1. Descripcion del puesto")

    input_mode = st.radio(
        "Formato de la oferta",
        ["Texto libre", "Documento PDF"],
        horizontal=True,
    )

    description = ""

    if input_mode == "Texto libre":
        description = st.text_area(
            "Job Description",
            placeholder=(
                "Pega aqui la descripcion completa "
                "de cualquier oferta de empleo..."
            ),
            height=250,
            max_chars=20000,
        )

    else:
        job_file = st.file_uploader(
            "Cargar oferta de empleo en PDF",
            type=["pdf"],
            key="job_description_pdf",
        )

        if job_file is not None:
            try:
                job_document = read_resume(
                    job_file.name,
                    job_file.getvalue(),
                )
                description = job_document.text

                st.text_area(
                    "Texto extraido del PDF",
                    value=description,
                    height=200,
                    disabled=True,
                )

            except ValueError as error:
                st.error(str(error))

    mode = st.radio(
        "Motor de interpretacion",
        ["Modo local (sin API key)", "Gemini AI"],
        horizontal=True,
    )

    use_ai = mode == "Gemini AI"
    api_key = None
    consent = False

    if use_ai:
        api_key = st.text_input(
            "API key de Gemini (opcional si esta configurada)",
            type="password",
        )

        st.caption(
            "Solo se envia a Gemini la descripcion "
            "del puesto. Los CV se procesan localmente."
        )

        consent = st.checkbox(
            "Autorizo el envio de esta oferta ficticia a Gemini."
        )

    fingerprint = hashlib.sha256(
        (description + mode).encode("utf-8")
    ).hexdigest()

    if st.button(
        "Interpretar oferta de empleo",
        type="primary",
        disabled=use_ai and not consent,
    ):
        st.session_state.pop("sr_job_result", None)

        try:
            with st.spinner("Interpretando la oferta..."):
                result, warning = interpret_description(
                    description,
                    use_ai=use_ai,
                    api_key=api_key,
                )

            st.session_state["sr_job_result"] = result
            st.session_state["sr_job_warning"] = warning
            st.session_state["sr_job_fingerprint"] = fingerprint
            st.session_state["sr_job_title"] = result.title
            st.session_state["sr_job_requirements"] = (
                "\n".join(result.requirements)
            )

        except ValueError as error:
            st.error(str(error))

    result = st.session_state.get("sr_job_result")

    if (
        result is None
        or st.session_state.get("sr_job_fingerprint")
        != fingerprint
    ):
        st.info(
            "Introduce una oferta e interpretala "
            "para continuar."
        )
        return

    warning = st.session_state.get("sr_job_warning")

    if warning:
        st.warning(warning)

    st.success(
        "Oferta interpretada mediante: "
        + result.method.upper()
    )

    st.divider()
    st.subheader("2. Revision de requisitos profesionales")

    st.caption(
        "Revisa, modifica y confirma los requisitos "
        "antes de consultar los documentos."
    )

    vacancy = st.text_input(
        "Nombre de la vacante",
        key="sr_job_title",
        max_chars=150,
    )

    requirements_text = st.text_area(
        "Requisitos profesionales editables",
        key="sr_job_requirements",
        height=250,
        max_chars=6000,
        help="Introduce un requisito por linea.",
    )

    reviewed = st.checkbox(
        "He revisado los requisitos profesionales."
    )

    if not reviewed:
        return

    st.divider()
    st.subheader("3. Carga de curriculums")

    uploaded_files = st.file_uploader(
        "Cargar curriculums en PDF",
        type=["pdf"],
        accept_multiple_files=True,
        key="sr_resume_files",
    )

    st.caption(
        "Maximo 10 documentos, 10 MB y 20 paginas "
        "por documento. No admite PDF escaneados."
    )

    requirements = parse_requirements(
        requirements_text
    )

    confirmed = st.checkbox(
        "Confirmo que utilizo documentos ficticios "
        "para esta demostracion academica."
    )

    if not confirmed:
        return

    if not vacancy.strip() or not requirements:
        st.warning(
            "Introduce una vacante y sus requisitos."
        )
        return

    if len(requirements) > 20:
        st.warning("Introduce un maximo de 20 requisitos.")
        return

    if not uploaded_files:
        st.info(
            "Carga los documentos PDF para comenzar."
        )
        return

    if len(uploaded_files) > 10:
        st.error("El maximo es de 10 documentos.")
        return

    documents = []

    for uploaded in uploaded_files:

        try:
            document = read_resume(
                uploaded.name,
                uploaded.getvalue(),
            )

            documents.append(document)

        except ValueError as error:
            st.error(
                f"{uploaded.name}: {error}"
            )

    if not documents:
        return

    st.divider()

    st.subheader("4. Resumen documental")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Documentos procesados",
        len(documents),
    )

    col2.metric(
        "Paginas revisadas",
        sum(doc.page_count for doc in documents),
    )

    col3.metric(
        "Requisitos de la vacante",
        len(requirements),
    )

    col4.metric(
        "Preguntas preparadas",
        len(requirements),
    )

    st.divider()

    tab1, tab2, tab3 = st.tabs(
        [
            "Evidencias documentales",
            "Guia de entrevista",
            "Informe profesional",
        ]
    )

    with tab1:

        st.subheader("Evidencias documentales")

        st.caption(
            "Busqueda literal de menciones. "
            "Una coincidencia no acredita una competencia."
        )

        for index, document in enumerate(
            documents, start=1
        ):

            with st.expander(
                f"Documento {index} | {document.filename}",
                expanded=(index == 1),
            ):

                evidence = find_evidence(
                    document,
                    requirements,
                )

                st.caption(
                    f"Paginas procesadas: "
                    f"{document.page_count}"
                )

                for requirement in requirements:

                    st.markdown("**Requisito:**")
                    st.text(requirement)

                    matches = [
                        item for item in evidence
                        if item.requirement == requirement
                    ]

                    if matches:

                        for item in matches:

                            st.caption(
                                f"Mencion localizada | "
                                f"Pagina {item.page}"
                            )

                            st.text(item.excerpt)

                    else:

                        st.caption(
                            "Sin mencion textual localizada. "
                            "Pendiente de verificacion humana."
                        )

                    st.divider()

    with tab2:

        st.subheader("Preparacion de entrevistas")

        st.write(
            "Preguntas comunes basadas en los "
            "requisitos profesionales de la vacante."
        )

        for index, question in enumerate(
            interview_questions(requirements),
            start=1,
        ):
            st.text(f"{index}. {question}")

        st.info(
            "Las preguntas son orientativas y deben "
            "ser revisadas por el profesional de RRHH."
        )

    with tab3:

        st.subheader("Exportacion del informe")

        st.write(
            "Descarga un documento PDF con los requisitos, "
            "referencias documentales y preguntas "
            "de entrevista."
        )

        try:

            report = generate_report(
                vacancy=vacancy,
                requirements=requirements,
                documents=documents,
            )

            st.download_button(
                label="Descargar informe profesional PDF",
                data=report,
                file_name="SmartRecruit_Informe.pdf",
                mime="application/pdf",
                type="primary",
            )

        except Exception:
            st.error(
                "No se pudo generar el informe PDF."
            )

        st.caption(
            "Procesamiento local. No se envian los "
            "documentos a servicios externos de IA."
        )
