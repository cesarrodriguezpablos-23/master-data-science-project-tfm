"""Data quality and exploratory analysis dashboard."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from app.data_loader import figure_path


PRIMARY = "#0D9488"
SECONDARY = "#102238"
NEUTRAL = "#94A3B8"


def render(reports):
    eda = reports["eda_summary"]
    gold = reports["gold_quality"]
    silver = reports["silver_quality"]

    st.title("Analisis de datos")

    st.caption(
        "Exploracion, calidad y trazabilidad "
        "del conjunto de datos JTH."
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Procesos originales",
        f'{eda["total_processes"]:,}'.replace(",", "."),
    )

    c2.metric(
        "Procesos Gold",
        f'{gold["final_rows"]:,}'.replace(",", "."),
    )

    c3.metric(
        "Cobertura etiquetada",
        f'{eda["labelled_coverage_percent"]:.2f}%',
    )

    c4.metric(
        "Resultados desconocidos",
        f'{eda["unknown"]:,}'.replace(",", "."),
    )

    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs([
        "Preparacion de datos",
        "Calidad y valores nulos",
        "Exploracion temporal",
        "Galeria EDA",
    ])

    with tab1:
        st.subheader("Arquitectura Bronze - Silver - Gold")

        a, b, c = st.columns(3)

        with a:
            st.markdown("### Bronze")
            st.write(
                "Datos originales descargados desde "
                "Zenodo y verificados mediante MD5."
            )

        with b:
            st.markdown("### Silver")
            st.write(
                "Normalizacion, limpieza, validacion "
                "de claves y almacenamiento Parquet."
            )

        with c:
            st.markdown("### Gold")
            st.write(
                "Poblacion de desarrollo, etiquetas "
                "validas y ocho variables predictivas."
            )

        st.divider()

        st.subheader("Reduccion de la poblacion")

        fig = go.Figure(go.Funnel(
            y=[
                "Procesos de desarrollo",
                "Procesos etiquetados",
                "Procesos Gold",
            ],
            x=[
                eda["total_processes"],
                eda["labelled_processes"],
                gold["final_rows"],
            ],
            textinfo="value+percent initial",
            marker=dict(
                color=[SECONDARY, "#3979B8", PRIMARY]
            ),
        ))

        fig.update_layout(
            height=360,
            margin=dict(l=20, r=20, t=20, b=20),
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="data_funnel",
        )

        st.subheader("Criterios de exclusion")

        exclusions = pd.DataFrame([
            {
                "Criterio": "Resultado desconocido",
                "Procesos": gold["unknown_outcomes"],
            },
            {
                "Criterio": "Sin fecha inicial",
                "Procesos": gold[
                    "excluded_missing_initial_date"
                ],
            },
            {
                "Criterio": "Orden temporal invalido",
                "Procesos": gold[
                    "excluded_invalid_event_order"
                ],
            },
        ])

        st.dataframe(
            exclusions,
            hide_index=True,
            width="stretch",
        )

        st.info(
            "Los resultados desconocidos no se "
            "consideran automaticamente negativos."
        )

    with tab2:
        st.subheader("Integridad de los datos")

        a, b, c = st.columns(3)

        a.metric(
            "Referencias de candidatos ausentes",
            silver["missing_candidate_references"],
        )

        b.metric(
            "Referencias de ofertas ausentes",
            silver["missing_job_references"],
        )

        c.metric(
            "Fechas de etiqueta ausentes",
            gold["missing_label_available_date"],
        )

        st.subheader("Valores nulos en Gold")

        missing = pd.DataFrame([
            {
                "Variable": feature,
                "Nulos (%)": value,
            }
            for feature, value in
            gold["missing_percent"].items()
        ]).sort_values("Nulos (%)")

        fig = px.bar(
            missing,
            x="Nulos (%)",
            y="Variable",
            orientation="h",
            text_auto=".2f",
            color_discrete_sequence=[PRIMARY],
        )

        fig.update_layout(
            height=400,
            margin=dict(l=10, r=30, t=20, b=20),
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="data_missing",
        )

        st.caption(
            "La imputacion de valores ausentes se "
            "ajusta exclusivamente con entrenamiento."
        )

        st.subheader("Variables predictivas")

        st.dataframe(
            pd.DataFrame({
                "Variable": gold["features"]
            }),
            hide_index=True,
            width="stretch",
        )

    with tab3:
        st.subheader("Evolucion de la tasa positiva")

        annual = pd.DataFrame([
            {
                "Anio": int(year),
                "Tasa positiva (%)": value,
            }
            for year, value in
            eda["annual_positive_rate_percent"].items()
        ]).sort_values("Anio")

        years = st.slider(
            "Periodo de analisis",
            min_value=int(annual["Anio"].min()),
            max_value=int(annual["Anio"].max()),
            value=(
                int(annual["Anio"].min()),
                int(annual["Anio"].max()),
            ),
        )

        filtered = annual[
            annual["Anio"].between(years[0], years[1])
        ]

        fig = px.line(
            filtered,
            x="Anio",
            y="Tasa positiva (%)",
            markers=True,
            color_discrete_sequence=[PRIMARY],
        )

        fig.update_layout(
            height=400,
            yaxis=dict(range=[0, 100]),
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="data_temporal",
        )

        st.dataframe(
            filtered,
            hide_index=True,
            width="stretch",
        )

        st.warning(
            "Existe una variacion temporal importante. "
            "No puede atribuirse a una causa concreta "
            "sin evidencia adicional."
        )

    with tab4:
        st.subheader("Resultados del analisis exploratorio")

        figures = {
            "Distribucion de resultados":
                "01_distribucion_resultados.png",
            "Variable objetivo":
                "02_variable_objetivo.png",
            "Nulos en candidatos":
                "03_nulos_candidatos.png",
            "Nulos en ofertas":
                "04_nulos_ofertas.png",
            "Etapas de seleccion":
                "05_etapas_seleccion.png",
            "Evolucion temporal":
                "06_evolucion_temporal.png",
            "Tasa positiva anual":
                "07_tasa_positiva_anual.png",
            "Areas profesionales":
                "08_areas_profesionales.png",
        }

        selected = st.selectbox(
            "Selecciona un grafico",
            list(figures.keys()),
        )

        path = figure_path(figures[selected])

        st.image(
            str(path),
            width="stretch",
        )

        st.download_button(
            "Descargar grafico PNG",
            data=path.read_bytes(),
            file_name=path.name,
            mime="image/png",
        )

    st.divider()

    st.caption(
        "Fuente: Job Tracking History (JTH), "
        "Zenodo 21390581. Licencia CC BY-NC 4.0."
    )
