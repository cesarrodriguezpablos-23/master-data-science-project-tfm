"""Machine learning evaluation dashboard."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from app.data_loader import figure_path


PRIMARY = "#0D9488"
SECONDARY = "#102238"
NEUTRAL = "#94A3B8"

MODEL_NAMES = {
    "dummy": "Baseline",
    "logistic_regression": "Regresion logistica",
    "random_forest": "Random Forest",
    "xgboost": "XGBoost",
}

METRICS = {
    "average_precision": "Average Precision",
    "roc_auc": "ROC-AUC",
    "balanced_accuracy": "Balanced Accuracy",
    "precision": "Precision",
    "recall": "Recall",
    "f1": "F1",
    "accuracy": "Accuracy",
    "brier_score": "Brier Score",
    "log_loss": "Log Loss",
}


def comparison_table(model, baseline):
    return pd.DataFrame([
        {
            "Metrica": label,
            "Random Forest": round(model[key], 4),
            "Baseline": round(baseline[key], 4),
            "Diferencia": round(
                model[key] - baseline[key], 4
            ),
        }
        for key, label in METRICS.items()
    ])


def render(reports):
    initial = reports["initial_model_results"]
    tuning = reports["tuning_results"]
    final = reports["final_evaluation"]
    tracking = reports["mlflow_summary"]

    test = final["test"]
    baseline = final["baseline_test"]

    st.title("Machine Learning")

    st.caption(
        "Entrenamiento, seleccion de modelos, "
        "optimizacion y evaluacion temporal independiente."
    )

    a, b, c, d = st.columns(4)

    a.metric("Modelos iniciales", initial["total_experiments"])
    b.metric("Configuraciones evaluadas", tuning["total_trials"])
    c.metric("Registros MLflow", tracking["total_runs"])
    d.metric("Modelo seleccionado", "Random Forest")

    st.warning(
        "Modelo experimental. No aprobado para "
        "decisiones individuales de contratacion."
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "Comparacion de modelos",
        "Optimizacion",
        "Evaluacion final",
        "Ofertas no vistas",
    ])

    with tab1:
        st.subheader("Experimentos iniciales")

        st.write(
            "Comparacion de cuatro algoritmos "
            "en dos estrategias de particion temporal."
        )

        metric = st.selectbox(
            "Metrica de comparacion",
            options=[
                "average_precision",
                "roc_auc",
                "balanced_accuracy",
                "f1",
                "recall",
                "precision",
                "accuracy",
            ],
            format_func=lambda key: METRICS[key],
            key="ml_initial_metric",
        )

        partition = st.radio(
            "Conjunto de evaluacion",
            ["Validacion comun", "Validacion propia"],
            horizontal=True,
        )

        partition_key = (
            "common_validation"
            if partition == "Validacion comun"
            else "validation"
        )

        rows = []

        for result in initial["results"]:
            scores = result[partition_key]

            rows.append({
                "Experimento": result["experiment"],
                "Modelo": MODEL_NAMES.get(
                    result["model"],
                    result["model"],
                ),
                "Valor": scores[metric],
                "Procesos": scores["rows"],
                "Tiempo (s)": round(
                    result["training_seconds"], 3
                ),
            })

        frame = pd.DataFrame(rows)

        fig = px.bar(
            frame,
            x="Modelo",
            y="Valor",
            color="Experimento",
            barmode="group",
            text_auto=".4f",
            color_discrete_sequence=[
                NEUTRAL,
                PRIMARY,
            ],
        )

        fig.update_layout(
            height=440,
            yaxis_title=METRICS[metric],
            yaxis=dict(range=[0, 1]),
            margin=dict(l=20, r=20, t=30, b=20),
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="ml_initial_comparison",
        )

        st.dataframe(
            frame,
            hide_index=True,
            width="stretch",
        )

        st.info(
            "La validacion comun permite comparar "
            "ambas estrategias sobre el mismo periodo. "
            "El conjunto de test no se utilizo "
            "para seleccionar los modelos."
        )

    with tab2:
        st.subheader("Optimizacion de hiperparametros")

        st.write(
            "Se evaluaron 50 configuraciones utilizando "
            "Average Precision como criterio de seleccion."
        )

        ranking = pd.DataFrame([
            {
                "Modelo": MODEL_NAMES.get(
                    item["model"],
                    item["model"],
                ),
                "Average Precision":
                    item["validation"]["average_precision"],
                "ROC-AUC":
                    item["validation"]["roc_auc"],
                "F1":
                    item["validation"]["f1"],
            }
            for item in tuning["ranking"]
        ])

        fig = px.bar(
            ranking,
            x="Modelo",
            y="Average Precision",
            text_auto=".5f",
            color="Modelo",
            color_discrete_sequence=[
                PRIMARY,
                "#3979B8",
                NEUTRAL,
            ],
        )

        fig.update_layout(
            height=380,
            showlegend=False,
            margin=dict(l=20, r=20, t=30, b=20),
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="ml_tuning_ranking",
        )

        st.dataframe(
            ranking,
            hide_index=True,
            width="stretch",
        )

        st.subheader("Hiperparametros seleccionados")

        parameters = pd.DataFrame([
            {
                "Parametro": key.replace("model__", ""),
                "Valor": str(value),
            }
            for key, value in final["parameters"].items()
        ])

        st.dataframe(
            parameters,
            hide_index=True,
            width="stretch",
        )

        st.subheader("Explorador de configuraciones")

        selected = st.selectbox(
            "Seleccionar algoritmo",
            ["logistic_regression", "random_forest", "xgboost"],
            format_func=lambda key: MODEL_NAMES[key],
            key="ml_tuning_model",
        )

        trials = pd.DataFrame([
            {
                "Configuracion": str(item["trial"]),
                "Average Precision":
                    item["validation"]["average_precision"],
                "ROC-AUC":
                    item["validation"]["roc_auc"],
                "Tiempo (s)": round(
                    item["training_seconds"], 3
                ),
                "Parametros": str(item["parameters"]),
            }
            for item in tuning["all_trials"]
            if item["model"] == selected
        ]).sort_values(
            "Average Precision",
            ascending=False,
        )

        st.dataframe(
            trials,
            hide_index=True,
            width="stretch",
        )

        st.caption(
            "Random Forest obtuvo el mayor AP en "
            "validacion, con una diferencia muy pequena "
            "respecto a XGBoost."
        )

    with tab3:
        st.subheader("Evaluacion independiente - Test 2025")

        a, b, c, d = st.columns(4)

        a.metric(
            "ROC-AUC",
            f'{test["roc_auc"]:.4f}',
        )

        b.metric(
            "Average Precision",
            f'{test["average_precision"]:.4f}',
        )

        c.metric(
            "Recall",
            f'{test["recall"]:.2%}',
        )

        d.metric(
            "F1",
            f'{test["f1"]:.4f}',
        )

        st.dataframe(
            comparison_table(test, baseline),
            hide_index=True,
            width="stretch",
        )

        st.caption(
            "En Brier Score y Log Loss, un valor "
            "inferior representa un mejor resultado."
        )

        st.subheader("Matriz de confusion")

        cm = test["confusion_matrix"]

        fig = go.Figure(go.Heatmap(
            z=[
                [cm["tn"], cm["fp"]],
                [cm["fn"], cm["tp"]],
            ],
            x=["Negativo", "Positivo"],
            y=["Negativo", "Positivo"],
            text=[
                [cm["tn"], cm["fp"]],
                [cm["fn"], cm["tp"]],
            ],
            texttemplate="%{text}",
            colorscale=[
                [0, "#E8EEF5"],
                [1, PRIMARY],
            ],
            showscale=False,
        ))

        fig.update_layout(
            height=350,
            xaxis_title="Prediccion",
            yaxis_title="Resultado real",
        )

        fig.update_yaxes(autorange="reversed")

        st.plotly_chart(
            fig,
            width="stretch",
            key="ml_confusion_matrix",
        )

        a, b, c, d = st.columns(4)

        a.metric("Verdaderos negativos", cm["tn"])
        b.metric("Falsos positivos", cm["fp"])
        c.metric("Falsos negativos", cm["fn"])
        d.metric("Verdaderos positivos", cm["tp"])

        st.subheader("Curvas de evaluacion")

        left, right = st.columns(2)

        with left:
            st.image(
                str(figure_path("10_curva_roc_test.png")),
                width="stretch",
            )

        with right:
            st.image(
                str(figure_path(
                    "11_curva_precision_recall_test.png"
                )),
                width="stretch",
            )

        st.warning(
            "La capacidad discriminativa es limitada. "
            "El modelo presenta un recall bajo y "
            "peores resultados probabilisticos "
            "que el baseline en Brier Score y Log Loss."
        )

    with tab4:
        st.subheader("Generalizacion a ofertas no vistas")

        unseen = final["unseen_jobs_test"]
        unseen_baseline = final["unseen_jobs_baseline"]

        a, b, c, d = st.columns(4)

        a.metric("Procesos evaluados", unseen["rows"])
        b.metric("Ofertas no vistas", final["unseen_unique_jobs"])

        c.metric(
            "ROC-AUC",
            f'{unseen["roc_auc"]:.4f}',
        )

        d.metric(
            "Average Precision",
            f'{unseen["average_precision"]:.4f}',
        )

        st.write(
            "Subconjunto de test correspondiente a ofertas "
            "ausentes tanto del entrenamiento como "
            "de la validacion del modelo seleccionado."
        )

        st.dataframe(
            comparison_table(unseen, unseen_baseline),
            hide_index=True,
            width="stretch",
        )

        metrics = [
            "average_precision",
            "roc_auc",
            "balanced_accuracy",
        ]

        fig = go.Figure()

        fig.add_trace(go.Bar(
            name="Random Forest",
            x=[METRICS[key] for key in metrics],
            y=[unseen[key] for key in metrics],
            marker_color=PRIMARY,
            text=[f"{unseen[key]:.4f}" for key in metrics],
            textposition="outside",
        ))

        fig.add_trace(go.Bar(
            name="Baseline",
            x=[METRICS[key] for key in metrics],
            y=[unseen_baseline[key] for key in metrics],
            marker_color=NEUTRAL,
            text=[
                f"{unseen_baseline[key]:.4f}"
                for key in metrics
            ],
            textposition="outside",
        ))

        fig.update_layout(
            height=400,
            barmode="group",
            yaxis=dict(range=[0, 1]),
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="ml_unseen_comparison",
        )

        st.warning(
            "La mejora observada en este subconjunto "
            "no demuestra por si sola una generalizacion "
            "robusta ni una utilidad operativa."
        )

    st.divider()

    st.caption(
        "Resultados reproducibles mediante los scripts "
        "de entrenamiento y evaluacion del repositorio."
    )
