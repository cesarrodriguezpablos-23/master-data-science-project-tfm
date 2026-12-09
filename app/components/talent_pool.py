import pandas as pd
import streamlit as st

from src.recruitment.database import initialize_database
from src.recruitment.demo_data import seed_demo_database
from src.recruitment.talent_pool import (
    list_candidates,
    list_documents,
    load_document,
    search_documents,
    delete_candidate,
)


def render():

    initialize_database()

    st.markdown(
        """
        <div class="hero">
            <div class="brand-label">
                SMARTRECRUIT AI | TALENT MANAGEMENT
            </div>
            <h1>Talent Pool</h1>
            <p>
                Consulta y gestiona tu base de datos
                de talento, explora los perfiles registrados
                y recupera documentacion profesional desde
                un unico espacio de trabajo.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.info(
        "Entorno academico de demostracion. "
        "Utiliza exclusivamente perfiles ficticios."
    )

    candidates = list_candidates()
    documents = list_documents()

    areas = sorted({
        item["professional_area"]
        for item in candidates
        if item["professional_area"]
    })

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Perfiles registrados", len(candidates))
    col2.metric("Documentos", len(documents))
    col3.metric("Areas profesionales", len(areas))
    col4.metric("Almacenamiento", "SQLite")

    st.divider()

    tab1, tab2, tab3 = st.tabs([
        "Base de talento",
        "Busqueda documental",
        "Gestion de registros",
    ])

    with tab1:

        st.subheader("Base de datos de talento")

        if not candidates:

            st.info("Todavia no hay perfiles registrados.")

            if st.button("Cargar 30 perfiles de demostracion"):

                seed_demo_database()
                st.rerun()

        else:

            selected_area = st.selectbox(
                "Filtrar por area profesional",
                ["Todas"] + areas,
            )

            filtered = [
                item for item in candidates
                if selected_area == "Todas"
                or item["professional_area"] == selected_area
            ]

            frame = pd.DataFrame(filtered)

            frame = frame.rename(columns={
                "candidate_id": "ID",
                "display_name": "Perfil profesional",
                "professional_area": "Area",
                "created_at": "Fecha de registro",
                "document_count": "Documentos",
            })

            st.dataframe(
                frame,
                hide_index=True,
                use_container_width=True,
            )

            st.caption(
                f"Mostrando {len(filtered)} perfiles."
            )

            if areas:

                distribution = (
                    pd.DataFrame(candidates)
                    .groupby("professional_area")
                    .size()
                    .rename("Perfiles")
                )

                st.subheader("Distribucion del talento")

                st.bar_chart(distribution)

    with tab2:

        st.subheader("Buscador de documentacion profesional")

        query = st.text_input(
            "Competencia, tecnologia o termino profesional",
            placeholder="Ejemplo: Python, SAP, Kubernetes...",
        )

        st.caption(
            "Busqueda textual de referencias documentales. "
            "No determina la idoneidad de una persona."
        )

        if query.strip():

            matches = search_documents(query)

            st.metric(
                "Documentos con menciones",
                len({
                    item["document_id"]
                    for item in matches
                }),
            )

            if not matches:

                st.info(
                    "No se han localizado menciones textuales."
                )

            for match in matches:

                with st.expander(
                    f"{match['display_name']} | "
                    f"Pagina {match['page_number']}"
                ):

                    st.caption(
                        f"Area: {match['professional_area']}"
                    )

                    st.caption(
                        f"Documento: {match['filename']}"
                    )

                    st.text(match["extracted_text"])

    with tab3:

        st.subheader("Gestion de perfiles y documentos")

        if not candidates:

            st.info("No hay perfiles registrados.")

        else:

            candidate_map = {
                item["candidate_id"]: item
                for item in candidates
            }

            selected_id = st.selectbox(
                "Seleccionar perfil",
                options=list(candidate_map),
                format_func=lambda value: (
                    f"{value} | "
                    f"{candidate_map[value]['display_name']}"
                ),
            )

            candidate = candidate_map[selected_id]

            st.write(
                "Area profesional:",
                candidate["professional_area"] or "Sin especificar",
            )

            candidate_documents = [
                item for item in documents
                if item["candidate_id"] == selected_id
            ]

            for item in candidate_documents:

                with st.expander(item["filename"]):

                    document = load_document(
                        item["document_id"]
                    )

                    for page in document.pages:

                        st.caption(f"Pagina {page.number}")
                        st.text(page.text)

            st.divider()

            st.warning(
                "Eliminar un perfil tambien elimina sus "
                "documentos y referencias asociadas."
            )

            confirm_delete = st.checkbox(
                "Confirmo la eliminacion permanente.",
                key=f"delete_candidate_{selected_id}",
            )

            if st.button(
                "Eliminar perfil",
                disabled=not confirm_delete,
            ):

                delete_candidate(selected_id)
                st.rerun()
