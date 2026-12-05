"""Model interpretability and uncertainty dashboard."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from app.data_loader import figure_path


PRIMARY = "#0D9488"
SECONDARY = "#102238"
NEUTRAL = "#94A3B8"


def render(reports):
    analysis = reports["model_analysis"]
    final = reports["final_evaluation"]
    bootstrap = analysis["bootstrap"]

    st.title("Interpretabilidad")

    st.caption(
        "Importancia de variables, analisis de errores "
        "e incertidumbre estadistica del modelo."
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "Variables analizadas",
        len(analysis["permutation_importance"]),
    )

    b.metric(
        "Tipos de contrato",
        len(analysis["contract_analysis"]),
    )

    c.metric(
        "Iteraciones bootstrap",
        bootstrap["valid_iterations"],
    )

    d.metric(
        "Ofertas en bootstrap",
        bootstrap["unique_jobs"],
    )

    st.warning(
        "La importancia predictiva no implica causalidad. "
        "Los resultados no deben utilizarse para "
        "evaluar individualmente a los candidatos."
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "Importancia de variables",
        "Analisis por contrato",
        "Incertidumbre estadistica",
        "Evidencias graficas",
    ])

    with tab1:
        st.subheader("Interpretacion del modelo")

        method = st.radio(
            "Metodo de interpretabilidad",
            [
                "Importancia por permutacion",
                "Importancia interna Random Forest",
            ],
            horizontal=True,
        )

        if method == "Importancia por permutacion":
            frame = pd.DataFrame(
                analysis["permutation_importance"]
            ).sort_values("importance_mean")

            fig = px.bar(
                frame,
                x="importance_mean",
                y="feature",
                orientation="h",
                error_x="importance_std",
                color="importance_mean",
                color_continuous_scale=[
                    "#C2410C",
                    "#E8EEF5",
                    PRIMARY,
                ],
                color_continuous_midpoint=0,
                labels={
                    "feature": "Variable",
                    "importance_mean": "Importancia media",
                    "importance_std": "Desviacion",
                },
            )

            fig.add_vline(
                x=0,
                line_dash="dash",
                line_color=SECONDARY,
            )

            fig.update_layout(
                height=480,
                coloraxis_showscale=False,
            )

            st.plotly_chart(
                fig,
                width="stretch",
                key="interpretability_permutation",
            )

            st.dataframe(
                frame.sort_values(
                    "importance_mean",
                    ascending=False,
                ),
                hide_index=True,
                width="stretch",
            )

            st.info(
                "La importancia por permutacion mide "
                "el cambio de Average Precision al "
                "alterar una variable en el test. "
                "Las barras de error representan "
                "la desviacion entre permutaciones, "
                "no intervalos de confianza."
            )

        else:
            frame = pd.DataFrame(
                analysis["impurity_importance"]
            ).sort_values("importance")

            fig = px.bar(
                frame,
                x="importance",
                y="feature",
                orientation="h",
                color_discrete_sequence=[PRIMARY],
                labels={
                    "feature": "Variable transformada",
                    "importance": "Importancia interna",
                },
            )

            fig.update_layout(height=480)

            st.plotly_chart(
                fig,
                width="stretch",
                key="interpretability_impurity",
            )

            st.dataframe(
                frame.sort_values(
                    "importance",
                    ascending=False,
                ),
                hide_index=True,
                width="stretch",
            )

            st.info(
                "La importancia interna describe "
                "la contribucion de las variables "
                "transformadas a las divisiones "
                "de los arboles del Random Forest."
            )

        st.caption(
            "El modelo utiliza caracteristicas de las "
            "ofertas, no atributos personales de candidatos."
        )

    with tab2:
        st.subheader("Rendimiento por tipo de contrato")

        frame = pd.DataFrame(
            analysis["contract_analysis"]
        )

        metrics = {
            "roc_auc": "ROC-AUC",
            "average_precision": "Average Precision",
            "recall": "Recall",
            "precision": "Precision",
            "f1": "F1",
            "balanced_accuracy": "Balanced Accuracy",
        }

        selected = st.selectbox(
            "Metrica de rendimiento",
            list(metrics.keys()),
            format_func=lambda key: metrics[key],
            key="interpretability_contract_metric",
        )

        fig = px.bar(
            frame,
            x="contract_type",
            y=selected,
            color="contract_type",
            text_auto=".4f",
            color_discrete_sequence=[
                PRIMARY,
                "#3979B8",
                NEUTRAL,
            ],
            labels={
                "contract_type": "Tipo de contrato",
                selected: metrics[selected],
            },
        )

        fig.update_layout(
            height=400,
            showlegend=False,
            yaxis=dict(range=[0, 1]),
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="interpretability_contracts",
        )

        columns = [
            "contract_type",
            "rows",
            "positive_rate",
            "roc_auc",
            "average_precision",
            "precision",
            "recall",
            "f1",
        ]

        st.dataframe(
            frame[columns].round(4),
            hide_index=True,
            width="stretch",
        )

        st.subheader("Distribucion de errores")

        errors = []

        for group in analysis["contract_analysis"]:
            cm = group["confusion_matrix"]

            for key, label in [
                ("tn", "Verdaderos negativos"),
                ("fp", "Falsos positivos"),
                ("fn", "Falsos negativos"),
                ("tp", "Verdaderos positivos"),
            ]:
                errors.append({
                    "Contrato": group["contract_type"],
                    "Resultado": label,
                    "Procesos": cm[key],
                })

        fig = px.bar(
            pd.DataFrame(errors),
            x="Contrato",
            y="Procesos",
            color="Resultado",
            barmode="stack",
            color_discrete_sequence=[
                "#94A3B8",
                "#F59E0B",
                "#C2410C",
                PRIMARY,
            ],
        )

        fig.update_layout(height=400)

        st.plotly_chart(
            fig,
            width="stretch",
            key="interpretability_contract_errors",
        )

        st.warning(
            "Las diferencias entre contratos son "
            "descriptivas. No constituyen una prueba "
            "de discriminacion ni de equidad. "
            "Los grupos presentan distintos tamanos "
            "y prevalencias."
        )

    with tab3:
        st.subheader("Intervalos de confianza del 95%")

        points = {
            "average_precision":
                final["test"]["average_precision"],
            "roc_auc":
                final["test"]["roc_auc"],
            "ap_improvement_vs_baseline":
                final["average_precision_absolute_improvement"],
        }

        labels = {
            "average_precision": "Average Precision",
            "roc_auc": "ROC-AUC",
            "ap_improvement_vs_baseline":
                "Mejora absoluta de AP",
        }

        references = {
            "average_precision":
                final["baseline_test"]["average_precision"],
            "roc_auc": 0.5,
            "ap_improvement_vs_baseline": 0.0,
        }

        intervals = []

        for key, point in points.items():
            interval = bootstrap[key]

            intervals.append({
                "Metrica": labels[key],
                "Estimacion": point,
                "Limite inferior": interval["lower_95"],
                "Limite superior": interval["upper_95"],
                "Referencia": references[key],
            })

        frame = pd.DataFrame(intervals)

        fig = go.Figure()

        for row in intervals:
            fig.add_trace(go.Scatter(
                x=[
                    row["Limite inferior"],
                    row["Limite superior"],
                ],
                y=[row["Metrica"], row["Metrica"]],
                mode="lines",
                line=dict(color=PRIMARY, width=5),
                showlegend=False,
            ))

        fig.add_trace(go.Scatter(
            x=frame["Estimacion"],
            y=frame["Metrica"],
            mode="markers",
            marker=dict(
                color=SECONDARY,
                size=12,
            ),
            name="Estimacion puntual",
        ))

        fig.add_trace(go.Scatter(
            x=frame["Referencia"],
            y=frame["Metrica"],
            mode="markers",
            marker=dict(
                color="#C2410C",
                size=12,
                symbol="diamond",
            ),
            name="Referencia",
        ))

        fig.update_layout(
            height=350,
            xaxis_title="Valor de la metrica",
            legend=dict(orientation="h"),
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="interpretability_bootstrap",
        )

        st.dataframe(
            frame.round(4),
            hide_index=True,
            width="stretch",
        )

        improvement = bootstrap[
            "ap_improvement_vs_baseline"
        ]

        lower = improvement["lower_95"]
        upper = improvement["upper_95"]

        st.metric(
            "Mejora absoluta de Average Precision",
            f'{points["ap_improvement_vs_baseline"]:.4f}',
        )

        st.write(
            f"Intervalo de confianza del 95%: "
            f"[{lower:.4f}, {upper:.4f}]"
        )

        if lower <= 0 <= upper:
            st.warning(
                "El intervalo incluye el cero. "
                "La superioridad frente al baseline "
                "no es estadisticamente concluyente."
            )

        st.subheader("Metodologia bootstrap")

        st.write(
            "Remuestreo por ofertas con reemplazo, "
            "manteniendo juntos los procesos "
            "asociados a cada oferta."
        )

        st.caption(
            "Se conserva la dependencia dentro de "
            "cada oferta, pero no se modela toda "
            "la dependencia entre candidatos repetidos."
        )

    with tab4:
        st.subheader("Galeria de interpretabilidad")

        figures = {
            "Importancia interna":
                "13_importancia_variables.png",
            "Importancia por permutacion":
                "14_permutation_importance.png",
            "Rendimiento por contrato":
                "15_rendimiento_por_contrato.png",
        }

        selected = st.selectbox(
            "Seleccionar evidencia",
            list(figures.keys()),
            key="interpretability_gallery",
        )

        path = figure_path(figures[selected])

        st.image(
            str(path),
            width="stretch",
        )

        st.download_button(
            "Descargar evidencia PNG",
            data=path.read_bytes(),
            file_name=path.name,
            mime="image/png",
        )

    st.divider()

    st.caption(
        "Analisis retrospectivo sobre el conjunto "
        "de test de 2025."
    )
