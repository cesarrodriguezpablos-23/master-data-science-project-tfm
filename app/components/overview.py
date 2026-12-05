"""Overview dashboard for SmartRecruit AI."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


PRIMARY = "#0D9488"
SECONDARY = "#102238"
NEUTRAL = "#94A3B8"


def format_number(value):
    return f"{value:,}".replace(",", ".")


def render(reports):
    gold = reports["gold_quality"]
    eda = reports["eda_summary"]
    final = reports["final_evaluation"]
    tracking = reports["mlflow_summary"]

    test = final["test"]
    baseline = final["baseline_test"]

    st.markdown(
        """
        <div class="hero">
            <div class="brand-label">RESEARCH ANALYTICS</div>
            <h1>SmartRecruit AI</h1>
            <p>Analisis inteligente de procesos historicos
            de seleccion tecnologica.</p>
            <p>TFM | Master en Data Science &amp; AI</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Indicadores principales")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Procesos analizados",
        format_number(gold["final_rows"]),
    )

    c2.metric(
        "Ofertas de desarrollo",
        format_number(eda["development_jobs"]),
    )

    c3.metric(
        "Variables predictivas",
        gold["feature_count"],
    )

    c4.metric(
        "Experimentos MLflow",
        tracking["total_runs"],
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Distribucion de resultados")

        distribution = pd.DataFrame({
            "Resultado": ["Positivo", "Negativo"],
            "Procesos": [
                gold["positive"],
                gold["negative"],
            ],
        })

        fig = px.pie(
            distribution,
            names="Resultado",
            values="Procesos",
            hole=0.65,
            color="Resultado",
            color_discrete_map={
                "Positivo": PRIMARY,
                "Negativo": NEUTRAL,
            },
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent",
        )

        fig.add_annotation(
            text=f'{gold["positive_rate_percent"]:.2f}%',
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=25, color=SECONDARY),
        )

        fig.update_layout(
            height=350,
            margin=dict(l=10, r=10, t=10, b=10),
            legend=dict(orientation="h"),
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="overview_distribution",
        )

        st.caption(
            "Resultado positivo: avance historico "
            "hasta entrevista o una etapa posterior."
        )

    with right:
        st.subheader("Rendimiento del modelo")

        labels = [
            "ROC-AUC",
            "Average Precision",
            "Balanced Accuracy",
        ]

        keys = [
            "roc_auc",
            "average_precision",
            "balanced_accuracy",
        ]

        fig = go.Figure()

        fig.add_trace(go.Bar(
            name="Random Forest",
            x=labels,
            y=[test[key] for key in keys],
            marker_color=PRIMARY,
            text=[f"{test[key]:.4f}" for key in keys],
            textposition="outside",
        ))

        fig.add_trace(go.Bar(
            name="Baseline",
            x=labels,
            y=[baseline[key] for key in keys],
            marker_color=NEUTRAL,
            text=[f"{baseline[key]:.4f}" for key in keys],
            textposition="outside",
        ))

        fig.update_layout(
            barmode="group",
            height=350,
            yaxis=dict(range=[0, 1]),
            margin=dict(l=10, r=10, t=10, b=10),
            legend=dict(orientation="h"),
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="overview_performance",
        )

        st.caption(
            "Evaluacion independiente sobre procesos de 2025."
        )

    st.divider()

    st.subheader("Evolucion temporal")

    annual = pd.DataFrame([
        {
            "Anio": str(year),
            "Tasa positiva (%)": value,
        }
        for year, value in
        eda["annual_positive_rate_percent"].items()
    ]).sort_values("Anio")

    fig = px.line(
        annual,
        x="Anio",
        y="Tasa positiva (%)",
        markers=True,
    )

    fig.update_traces(
        line=dict(color=PRIMARY, width=3),
        marker=dict(size=9),
    )

    fig.update_layout(
        height=330,
        yaxis=dict(range=[0, 100]),
        margin=dict(l=10, r=10, t=20, b=10),
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="overview_temporal",
    )

    st.caption(
        "La variacion temporal puede reflejar cambios "
        "en la poblacion o en el registro de resultados."
    )

    st.divider()

    st.subheader("Estado y alcance del proyecto")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Procesos de test",
        format_number(test["rows"]),
    )

    c2.metric(
        "Ofertas no vistas",
        final["unseen_unique_jobs"],
    )

    improvement = (
        test["average_precision"]
        / baseline["average_precision"] - 1
    ) * 100

    c3.metric(
        "Mejora relativa de AP",
        f"{improvement:.2f}%",
    )

    st.warning(
        "Modelo de investigacion academica. "
        "La mejora observada no es estadisticamente "
        "concluyente. No aprobado para decisiones "
        "individuales de contratacion."
    )

    with st.expander("Objetivo de SmartRecruit AI"):
        st.write(
            "Analizar si las caracteristicas de las ofertas "
            "tecnologicas contienen informacion predictiva "
            "sobre el avance historico de los procesos de "
            "seleccion, evaluando su generalizacion temporal, "
            "sus errores y sus limitaciones."
        )
