import json
from src.paths import resolve_workspace

import pandas as pd
import streamlit as st

from src.recruitment.report import generate_candidate_report

from src.recruitment.job_analyzer import analyze_job
from src.recruitment.pdf_reader import read_resume
from src.recruitment.talent_pool import (
    register_candidate,
    list_documents,
    load_document,
)
from src.recruitment.demo_data import seed_demo_database
from src.recruitment.talent_analysis import (
    analyze_talent_pool,
    filter_documentary_results,
    build_executive_summary,
)
from src.recruitment.interview_copilot import generate_interview
from src.recruitment.vacancies import (
    create_vacancy,
    list_vacancies,
    load_vacancy,
    associate_document,
    list_vacancy_documents,
)


def reset_results():

    for key in [
        "copilot_analysis",
        "copilot_description",
        "copilot_talent",
        "copilot_interviews",
        "copilot_vacancy_id",
        "copilot_filter_requirements",
        "copilot_comparison",
        "copilot_interview_profile",
    ]:
        st.session_state.pop(key, None)



def render_documentary_evidence(profile):
    """Show documentary references before executive summaries."""

    st.markdown("### Evidencias documentales")

    st.caption(
        "Clasificacion orientativa. Las referencias "
        "requieren validacion humana."
    )

    document = load_document(profile["document_id"])

    pages = {
        page.number: page.text
        for page in document.pages
    }

    pending = []

    for requirement in profile["requirements"]:

        st.markdown("**" + requirement["requirement"] + "**")
        st.caption("Prioridad: " + requirement["priority"])

        references = requirement["references"]

        confirmed = any(
            ref.get("classification") in (
                "experiencia_documentada",
                "competencia_declarada",
            )
            for ref in references
        )

        if not confirmed:
            pending.append(requirement["requirement"])

        if not references:
            st.warning("Sin evidencia localizada.")
            continue

        for reference in references:

            st.text(reference["excerpt"])

            st.caption(
                f"Documento: {profile['filename']} | "
                f"Pagina {reference['page']} | "
                f"Termino: {reference['term']}"
            )

            if (
                reference.get("classification")
                == "experiencia_documentada"
            ):
                st.success(
                    "Contexto de experiencia documentada"
                )
            elif (
                reference.get("classification")
                == "competencia_declarada"
            ):
                st.success(
                    "Competencia declarada en el CV"
                )
            else:
                st.warning(
                    "Mencion no acreditada. "
                    "Pendiente de verificar."
                )

            with st.expander(
                f"Consultar pagina {reference['page']} del CV"
            ):
                st.text(
                    pages.get(
                        reference["page"],
                        "Pagina no disponible.",
                    )
                )

    st.markdown("### Requisitos pendientes de verificar")

    if pending:
        for requirement in pending:
            st.write("-", requirement)

        st.caption(
            "Contrasta estos requisitos durante la entrevista."
        )
    else:
        st.info(
            "Todos los requisitos presentan competencias "
            "declaradas o experiencias descritas. "
            "La validacion profesional sigue siendo necesaria."
        )

    st.divider()


def render():

    st.markdown(
        """
        <div class="hero">
            <p>SMARTRECRUIT AI | RECRUITMENT INTELLIGENCE</p>
            <h1>Recruitment Copilot</h1>
            <p>
                Comprende ofertas, consulta tu base de talento
                y prepara entrevistas profesionales.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption(
        "Prototipo academico. Utiliza exclusivamente "
        "curriculums ficticios y ofertas publicas o simuladas."
    )

    api_key = st.text_input(
        "API key de Gemini (opcional si existe .env)",
        type="password",
        key="copilot_api_key",
    )

    synthetic = st.checkbox(
        "Confirmo que utilizo exclusivamente datos ficticios "
        "y autorizo el envio de extractos de prueba a Gemini.",
        key="copilot_synthetic",
    )

    documents = list_documents()

    analysis = st.session_state.get("copilot_analysis")
    talent = st.session_state.get("copilot_talent")

    interviews = st.session_state.setdefault(
        "copilot_interviews",
        {},
    )

    filtered_profiles = []

    if analysis and talent:

        requirement_names = list(dict.fromkeys(
            item["name"]
            for item in analysis["requirements"]
        ))

        mandatory = list(dict.fromkeys(
            item["name"]
            for item in analysis["requirements"]
            if item["priority"] == "obligatorio"
        ))

        with st.expander(
            "Criterios de busqueda documental",
            expanded=True,
        ):

            selected_requirements = st.multiselect(
                "Requisitos que deben aparecer en el CV",
                options=requirement_names,
                default=mandatory,
                key="copilot_filter_requirements",
            )

            minimum_coverage = st.slider(
                "Porcentaje minimo de coincidencia documental",
                min_value=0,
                max_value=100,
                value=70,
                step=5,
                format="%d%%",
                key="copilot_minimum_coverage",
            )

            filtered_profiles = filter_documentary_results(
                talent,
                selected_requirements,
                minimum_coverage=minimum_coverage,
            )

            st.caption(
                "Las coincidencias son referencias documentales "
                "pendientes de validacion profesional."
            )

        valid_ids = {
            item["document_id"]
            for item in filtered_profiles
        }

        if "copilot_comparison" in st.session_state:
            st.session_state["copilot_comparison"] = [
                value
                for value in st.session_state["copilot_comparison"]
                if value in valid_ids
            ]

        if (
            st.session_state.get("copilot_interview_profile")
            not in valid_ids
        ):
            st.session_state.pop(
                "copilot_interview_profile",
                None,
            )

    col1, col2, col3, col4, col5 = st.columns(5)

    col5.metric(
        "Perfiles con referencias",
        len(filtered_profiles),
    )

    col1.metric("Documentos registrados", len(documents))

    col2.metric(
        "Requisitos de la oferta",
        len(analysis["requirements"]) if analysis else 0,
    )

    col3.metric(
        "Perfiles consultados",
        talent["profiles_consulted"] if talent else 0,
    )

    col4.metric("Entrevistas preparadas", len(interviews))

    tabs = st.tabs([
        "01 | Job Description",
        "02 | Talent Discovery",
        "03 | Comparativa",
        "04 | Interview Copilot",
        "05 | Gestion de vacantes",
    ])

    with tabs[0]:

        st.subheader("Analisis inteligente de la oferta")

        mode = st.radio(
            "Formato de la oferta",
            ["Texto", "PDF"],
            horizontal=True,
            key="copilot_jd_mode",
        )

        description = ""

        if mode == "Texto":

            description = st.text_area(
                "Job Description",
                height=280,
                max_chars=20000,
                placeholder=(
                    "Introduce aqui la descripcion "
                    "completa de cualquier puesto..."
                ),
                key="copilot_jd_text",
            )

        else:

            uploaded = st.file_uploader(
                "Subir Job Description",
                type=["pdf"],
                max_upload_size=10,
                key="copilot_jd_pdf",
            )

            if uploaded:

                try:

                    document = read_resume(
                        uploaded.name,
                        uploaded.getvalue(),
                    )

                    description = document.text

                    st.text_area(
                        "Texto extraido",
                        value=description,
                        height=200,
                        disabled=True,
                    )

                except ValueError as error:

                    st.error(str(error))

        if st.button(
            "Analizar oferta con inteligencia artificial",
            type="primary",
            disabled=not synthetic or len(description.strip()) < 30,
        ):

            try:

                with st.spinner("Interpretando la oferta..."):

                    result = analyze_job(
                        description,
                        api_key=api_key or None,
                    )

                with st.spinner(
                    "Consultando toda la base de talento..."
                ):

                    talent_result = analyze_talent_pool(result)

                reset_results()

                st.session_state["copilot_analysis"] = result
                st.session_state["copilot_description"] = description
                st.session_state["copilot_talent"] = talent_result
                st.session_state["copilot_interviews"] = {}

                st.rerun()

            except Exception as error:

                st.error(
                    "No se pudo analizar la oferta."
                )

                st.code(
                    f"Tipo de error: {type(error).__name__} | "
                    f"Codigo: {getattr(error, 'code', 'N/A')}"
                )

                if isinstance(error, ValueError):
                    st.write(str(error))


        demo_path = (
            resolve_workspace()
            / "docs/demo/analisis_oferta_demo.json"
        )

        if demo_path.exists():

            if st.button("Cargar analisis de demostracion sin API"):

                result = json.loads(
                    demo_path.read_text(encoding="utf-8")
                )

                reset_results()

                st.session_state["copilot_analysis"] = result

                st.session_state["copilot_description"] = (
                    "Caso de demostracion precalculado: "
                    + result["title"]
                )

                st.rerun()

        if analysis:

            st.divider()

            st.header(analysis["title"])

            st.subheader("Resumen ejecutivo")
            st.write(analysis["executive_summary"])

            st.success(analysis["plain_explanation"])

            st.subheader("Responsabilidades principales")

            for item in analysis["responsibilities"]:
                st.write("-", item)

            st.subheader("Requisitos profesionales")

            rows = []

            for item in analysis["requirements"]:

                rows.append({
                    "Requisito": item["name"],
                    "Prioridad": item["priority"],
                    "Explicacion": item["explanation"],
                    "Fuente original": item["source_quote"],
                })

            st.dataframe(
                pd.DataFrame(rows),
                hide_index=True,
                use_container_width=True,
            )

            st.subheader("Diccionario tecnico")

            for item in analysis["glossary"]:

                with st.expander(item["term"]):

                    st.write("**Definicion:**", item["definition"])
                    st.write("**Ejemplo:**", item["example"])
                    st.write("**Utilidad:**", item["purpose"])

            st.subheader("Preguntas para el responsable del puesto")

            for item in analysis["clarification_questions"]:
                st.write("-", item)

        if talent:

            st.divider()

            st.header("Talent Discovery")

            st.caption(
                "Busqueda automatica en toda la base de talento."
            )

            col_a, col_b = st.columns(2)

            col_a.metric(
                "Perfiles consultados",
                talent["profiles_consulted"],
            )

            col_b.metric(
                "Documentos analizados",
                talent["documents_consulted"],
            )

            st.info(
                "Las referencias documentales no constituyen "
                "una evaluacion de idoneidad profesional."
            )

            for profile in filtered_profiles:

                references = [
                    item
                    for item in profile["requirements"]
                    if item["references"]
                ]


                with st.container(border=True):

                    st.subheader(profile["display_name"])

                    st.caption(
                        profile["professional_area"]
                        + " | "
                        + profile["filename"]
                    )

                    render_documentary_evidence(profile)

    with tabs[1]:

        st.subheader("Consulta de la base de talento")

        if not documents:

            if st.button("Cargar 30 perfiles ficticios"):

                seed_demo_database()

                st.rerun()

        area = st.text_input(
            "Area profesional de los nuevos documentos",
            key="copilot_area",
        )

        uploads = st.file_uploader(
            "Incorporar nuevos curriculums",
            type=["pdf"],
            accept_multiple_files=True,
            max_upload_size=10,
            key="copilot_cv_upload",
        )

        if st.button(
            "Registrar curriculums en la base de datos",
            disabled=not synthetic or not uploads,
        ):

            if len(uploads) > 20:

                st.error("Maximo 20 documentos por operacion.")

            else:

                created = 0
                duplicates = 0
                errors = []

                for uploaded in uploads:

                    try:

                        result = register_candidate(
                            uploaded.name,
                            uploaded.getvalue(),
                            professional_area=area,
                        )

                        if result["created"]:
                            created += 1
                        else:
                            duplicates += 1

                    except ValueError as error:

                        errors.append(
                            f"{uploaded.name}: {error}"
                        )

                st.session_state["copilot_upload_result"] = {
                    "created": created,
                    "duplicates": duplicates,
                    "errors": errors,
                }

                st.session_state.pop("copilot_talent", None)
                st.session_state.pop("copilot_interviews", None)

                st.rerun()

        upload_result = st.session_state.pop(
            "copilot_upload_result",
            None,
        )

        if upload_result:

            st.success(
                f"Nuevos: {upload_result['created']} | "
                f"Duplicados: {upload_result['duplicates']}"
            )

            for error in upload_result["errors"]:
                st.warning(error)

        st.divider()

        st.write(
            "El sistema consultara todos los documentos "
            "registrados, independientemente de su sector."
        )

        if st.button(
            "Consultar toda la base de talento",
            type="primary",
            disabled=not analysis or not documents,
        ):

            with st.spinner("Consultando documentos..."):

                st.session_state["copilot_talent"] = (
                    analyze_talent_pool(analysis)
                )

            st.session_state["copilot_interviews"] = {}

            st.rerun()

        if talent:

            st.success(
                f"Consulta completada: "
                f"{talent['profiles_consulted']} perfiles y "
                f"{talent['documents_consulted']} documentos."
            )

            st.metric(
                "Documentos que coinciden con la busqueda",
                len(filtered_profiles),
            )

            if not filtered_profiles:
                st.warning(
                    "No se localizaron documentos con referencias "
                    "al porcentaje minimo de requisitos seleccionado. "
                    "Revisa los criterios de busqueda."
                )

            for profile in filtered_profiles:
                with st.container(border=True):
                    st.subheader(profile["display_name"])
                    st.caption(profile["filename"])

                    render_documentary_evidence(profile)

                    st.markdown("**Resumen ejecutivo del perfil**")

                    summary = build_executive_summary(
                        analysis,
                        profile,
                    )

                    advanced_result = interviews.get(
                        profile["document_id"]
                    )

                    if advanced_result:

                        summary = advanced_result[
                            "documentary_summary"
                        ]

                        st.caption(
                            "Informe avanzado generado con Gemini. "
                            "Requiere revision humana."
                        )

                    else:

                        st.caption(
                            "Resumen documental automatico. "
                            "Prepara la entrevista para obtener "
                            "el informe avanzado mediante IA."
                        )

                    st.write(summary)

                    st.download_button(
                        "Descargar resumen ejecutivo",
                        data=summary,
                        file_name=(
                            f"resumen_perfil_"
                            f"{profile['document_id']}.txt"
                        ),
                        mime="text/plain",
                        key=(
                            f"executive_summary_"
                            f"{profile['document_id']}"
                        ),
                    )

                    report_data = generate_candidate_report(
                        analysis=analysis,
                        profile=profile,
                        summary=summary,
                        interview=advanced_result,
                    )

                    st.download_button(
                        "Descargar informe profesional PDF",
                        data=report_data,
                        file_name=(
                            f"SmartRecruit_Informe_"
                            f"{profile['document_id']}.pdf"
                        ),
                        mime="application/pdf",
                        key=(
                            f"candidate_report_"
                            f"{profile['document_id']}"
                        ),
                    )

                    document_id = profile["document_id"]

                    if st.button(
                        "Preparar entrevista personalizada",
                        key=f"prepare_interview_{document_id}",
                        disabled=not synthetic,
                        type="primary",
                    ):

                        try:

                            with st.spinner(
                                "Preparando entrevista personalizada..."
                            ):

                                result = generate_interview(
                                    analysis,
                                    profile,
                                    api_key=api_key or None,
                                    synthetic_confirmed=synthetic,
                                )

                            interviews[document_id] = result

                            st.session_state[
                                "copilot_interview_profile"
                            ] = document_id

                            st.rerun()

                        except Exception as error:

                            st.error(
                                "No se pudo preparar la entrevista."
                            )

                            st.caption(type(error).__name__)

                    if document_id in interviews:

                        st.success(
                            "Entrevista personalizada disponible "
                            "en 04 | Interview Copilot."
                        )

                    coverage = profile["documentary_coverage"]

                    if coverage is not None:

                        col1, col2 = st.columns(2)

                        with col1:
                            st.metric(
                                "Cobertura documental",
                                f"{coverage:.1f}%",
                            )
                            st.progress(coverage / 100)
                            st.caption(
                                "Referencias textuales localizadas."
                            )

                        with col2:
                            contextual = profile["contextualized_coverage"]

                            st.metric(
                                "Cobertura contextualizada",
                                f"{contextual:.1f}%",
                            )
                            st.progress(contextual / 100)
                            st.caption(
                                "Referencias con contexto de experiencia."
                            )

                        st.caption(
                            "Estos indicadores no constituyen "
                            "una puntuacion de idoneidad profesional."
                        )

                        st.caption(
                            f"{profile['matched_count']} de "
                            f"{profile['selected_count']} "
                            "requisitos con referencias"
                        )

                        st.caption(
                            "Los requisitos pendientes se muestran "
                            "junto a las evidencias documentales."
                        )

                    else:
                        st.info(
                            "Selecciona requisitos para calcular "
                            "la coincidencia documental."
                        )

                    references = [
                        item["requirement"]
                        for item in profile["requirements"]
                        if item["references"]
                    ]

                    st.write(
                        "Referencias localizadas:",
                        ", ".join(references) or "Ninguna",
                    )

    with tabs[2]:

        st.subheader("Comparativa documental de perfiles")

        st.info(
            "Las menciones localizadas no acreditan competencias. "
            "La ausencia de referencias tampoco demuestra "
            "falta de experiencia."
        )

        if not talent:

            st.info("Analiza una oferta y consulta el Talent Pool.")

        else:

            profiles = filtered_profiles

            options = {
                item["document_id"]: item["display_name"]
                for item in profiles
            }

            selected = st.multiselect(
                "Seleccionar perfiles para comparar",
                options=list(options),
                format_func=lambda value: options[value],
                key="copilot_comparison",
            )

            selected_profiles = [
                item for item in profiles
                if item["document_id"] in selected
            ]

            if selected_profiles:

                matrix = {}

                for profile in selected_profiles:

                    label = (
                        profile["display_name"]
                        + f" (#{profile['document_id']})"
                    )

                    matrix[label] = {
                        item["requirement"]: (
                            "Si - Competencia localizada"
                            if any(
                                ref.get("classification") in (
                                    "experiencia_documentada",
                                    "competencia_declarada",
                                )
                                for ref in item["references"]
                            )
                            else (
                                "Pendiente de verificar"
                                if item["references"]
                                else "Sin evidencia localizada"
                            )
                        )
                        for item in profile["requirements"]
                    }

                st.dataframe(
                    pd.DataFrame(matrix),
                    use_container_width=True,
                )

            for profile in selected_profiles:

                with st.expander(
                    profile["display_name"]
                    + " | "
                    + profile["filename"]
                ):

                    render_documentary_evidence(profile)

    with tabs[3]:

        st.subheader("Entrevistas personalizadas")

        if not talent:

            st.info("Consulta primero la base de talento.")

        else:

            profiles = {
                item["document_id"]: item
                for item in filtered_profiles
            }

            selected_id = st.selectbox(
                "Seleccionar perfil",
                options=list(profiles),
                format_func=lambda value: (
                    profiles[value]["display_name"]
                ),
                key="copilot_interview_profile",
            )

            if st.button(
                "Generar entrevista personalizada",
                type="primary",
                disabled=not synthetic or selected_id is None,
            ):

                try:

                    with st.spinner("Preparando entrevista..."):

                        result = generate_interview(
                            analysis,
                            profiles[selected_id],
                            api_key=api_key or None,
                            synthetic_confirmed=synthetic,
                        )

                    interviews[selected_id] = result

                    st.rerun()

                except Exception:

                    st.error(
                        "No se pudo generar la entrevista. "
                        "Comprueba la configuracion de Gemini."
                    )

            if selected_id in interviews:

                result = interviews[selected_id]

                st.warning(
                    "Contenido generado por IA. "
                    "Revisa las afirmaciones y referencias."
                )

                st.write(result["documentary_summary"])

                for index, item in enumerate(
                    result["questions"],
                    start=1,
                ):

                    with st.expander(
                        f"{index}. {item['question']}"
                    ):

                        st.write("**Requisito:**", item["requirement"])
                        st.write("**Motivo:**", item["reason"])
                        st.write(
                            "**Referencia:**",
                            item["document_reference"],
                        )
                        st.write(
                            "**Guia para el reclutador:**",
                            item["recruiter_explanation"],
                        )
                        st.write(
                            "**Conceptos tecnicos:**",
                            ", ".join(item["technical_concepts"]),
                        )
                        st.write(
                            "**Seguimiento:**",
                            item["follow_up"],
                        )

    with tabs[4]:

        st.subheader("Gestion de procesos de seleccion")

        if analysis:

            if st.button(
                "Guardar vacante actual",
                disabled=bool(
                    st.session_state.get("copilot_vacancy_id")
                ),
            ):

                vacancy_id = create_vacancy(
                    analysis["title"],
                    st.session_state["copilot_description"],
                    analysis,
                )

                st.session_state["copilot_vacancy_id"] = vacancy_id

                st.rerun()

        vacancies = list_vacancies()

        if vacancies:

            options = {
                item["vacancy_id"]: item["title"]
                for item in vacancies
            }

            vacancy_id = st.selectbox(
                "Vacantes registradas",
                options=list(options),
                format_func=lambda value: (
                    f"#{value} - {options[value]}"
                ),
            )

            if st.button("Recuperar vacante"):

                vacancy = load_vacancy(vacancy_id)

                reset_results()

                st.session_state["copilot_analysis"] = (
                    vacancy["analysis"]
                )

                st.session_state["copilot_description"] = (
                    vacancy["job_description"]
                )

                st.session_state["copilot_vacancy_id"] = vacancy_id

                st.rerun()

            document_options = {
                item["document_id"]: item["display_name"]
                for item in documents
            }

            document_id = st.selectbox(
                "Documento para asociar a la vacante",
                options=list(document_options),
                format_func=lambda value: document_options[value],
            )

            notes = st.text_area(
                "Observaciones del reclutador",
                key=f"copilot_notes_{vacancy_id}_{document_id}",
            )

            if st.button(
                "Guardar documento y observaciones",
                disabled=document_id is None,
            ):

                associate_document(
                    vacancy_id,
                    document_id,
                    notes,
                )

                st.success("Observaciones guardadas.")

            linked = list_vacancy_documents(vacancy_id)

            if linked:

                st.dataframe(
                    pd.DataFrame(linked),
                    hide_index=True,
                    use_container_width=True,
                )

        else:

            st.info("Todavia no hay vacantes registradas.")
