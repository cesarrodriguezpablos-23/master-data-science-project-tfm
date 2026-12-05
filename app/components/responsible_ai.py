"""Responsible AI and model governance dashboard."""

import json

import pandas as pd
import streamlit as st


def render(reports):
    final = reports["final_evaluation"]
    analysis = reports["model_analysis"]
    tracking = reports["mlflow_summary"]

    test = final["test"]

    interval = analysis["bootstrap"][
        "ap_improvement_vs_baseline"
    ]

    st.title("IA responsable")

    st.caption(
        "Gobernanza, transparencia, privacidad "
        "y evaluacion de riesgos de SmartRecruit AI."
    )

    a, b, c, d = st.columns(4)

    a.metric("Finalidad", "Investigacion")
    b.metric("Atributos personales", "0")
    c.metric("Supervision humana", "Necesaria")
    d.metric("Produccion", "No aprobado")

    st.error(
        "SmartRecruit AI es un prototipo academico. "
        "No debe utilizarse para seleccionar, "
        "descartar o clasificar candidatos reales."
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "Gobernanza y privacidad",
        "Matriz de riesgos",
        "Ficha del modelo",
        "Evaluacion de preparacion",
    ])

    with tab1:
        st.subheader("Principios de IA responsable")

        left, right = st.columns(2)

        with left:
            st.markdown("### Privacidad")

            st.write(
                "El frontal utiliza exclusivamente "
                "informes estadisticos agregados. "
                "No muestra perfiles individuales, "
                "curriculos ni identificadores."
            )

            st.markdown("### Minimizacion de datos")

            st.write(
                "El modelo utiliza ocho variables "
                "relacionadas con las ofertas y "
                "su antiguedad al inicio del proceso."
            )

            st.markdown("### Transparencia")

            st.write(
                "Se publican las metricas, los errores, "
                "las limitaciones y la metodologia "
                "de evaluacion del modelo."
            )

        with right:
            st.markdown("### Supervision humana")

            st.write(
                "El prototipo no automatiza decisiones "
                "de contratacion. Cualquier uso futuro "
                "requeriria una evaluacion independiente "
                "y mecanismos efectivos de supervision."
            )

            st.markdown("### Equidad")

            st.write(
                "No utilizar atributos personales "
                "no garantiza la ausencia de sesgos. "
                "Los resultados historicos pueden "
                "reflejar desigualdades previas."
            )

            st.markdown("### Trazabilidad")

            st.write(
                f'Se dispone de {tracking["total_runs"]} '
                "registros retrospectivos en MLflow "
                "y documentacion reproducible."
            )

        st.divider()

        st.subheader("Origen y licencia de los datos")

        st.markdown(
            """
            - Dataset: Job Tracking History (JTH).
            - Fuente: [Zenodo](https://zenodo.org/records/21390581).
            - Licencia: CC BY-NC 4.0.
            - Contexto geografico: Francia.
            - Finalidad del proyecto: investigacion academica.
            """
        )

        st.info(
            "Los datos originales estan seudonimizados. "
            "Esto no equivale a garantizar anonimato "
            "absoluto. No se realizan intentos "
            "de reidentificacion."
        )

        st.subheader("Marco regulatorio de referencia")

        st.write(
            "El Reglamento Europeo de Inteligencia "
            "Artificial contempla determinados sistemas "
            "de seleccion y contratacion como sistemas "
            "de alto riesgo. Tambien deben considerarse "
            "las obligaciones aplicables del RGPD."
        )

        st.markdown(
            "[Reglamento europeo de IA](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)"
            " | "
            "[RGPD](https://eur-lex.europa.eu/eli/reg/2016/679/oj)"
        )

        st.caption(
            "Esta seccion no constituye una certificacion "
            "de cumplimiento normativo ni una auditoria legal."
        )

    with tab2:
        st.subheader("Registro de riesgos")

        risks = pd.DataFrame([
            {
                "Riesgo": "Sesgo historico",
                "Nivel": "Alto",
                "Mitigacion":
                    "Interpretacion retrospectiva y "
                    "prohibicion de decisiones individuales.",
                "Estado": "Residual",
            },
            {
                "Riesgo": "Cambio temporal",
                "Nivel": "Alto",
                "Mitigacion":
                    "Particiones temporales y "
                    "evaluacion independiente en 2025.",
                "Estado": "Residual",
            },
            {
                "Riesgo": "Resultados desconocidos",
                "Nivel": "Alto",
                "Mitigacion":
                    "Excluir resultados no confirmados "
                    "y documentar la cobertura.",
                "Estado": "Residual",
            },
            {
                "Riesgo": "Capacidad predictiva limitada",
                "Nivel": "Alto",
                "Mitigacion":
                    "Comparacion con baseline, "
                    "bootstrap y restriccion de uso.",
                "Estado": "Residual",
            },
            {
                "Riesgo": "Exposicion de datos personales",
                "Nivel": "Alto",
                "Mitigacion":
                    "Frontal agregado y exclusion "
                    "de datos originales de GitHub.",
                "Estado": "Reducido",
            },
            {
                "Riesgo": "Errores en atributos inferidos",
                "Nivel": "Medio",
                "Mitigacion":
                    "Documentar el origen de las "
                    "variables y sus limitaciones.",
                "Estado": "Residual",
            },
            {
                "Riesgo": "Interpretacion causal incorrecta",
                "Nivel": "Alto",
                "Mitigacion":
                    "Advertencias en las paginas "
                    "de interpretabilidad.",
                "Estado": "Residual",
            },
            {
                "Riesgo": "Generalizacion geografica",
                "Nivel": "Alto",
                "Mitigacion":
                    "Limitar las conclusiones "
                    "al contexto del dataset.",
                "Estado": "Residual",
            },
        ])

        selected = st.selectbox(
            "Filtrar por nivel de riesgo",
            ["Todos", "Alto", "Medio"],
        )

        filtered = (
            risks if selected == "Todos"
            else risks[risks["Nivel"] == selected]
        )

        st.dataframe(
            filtered,
            hide_index=True,
            width="stretch",
        )

        st.download_button(
            "Descargar matriz de riesgos CSV",
            data=filtered.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="smartrecruit_riesgos.csv",
            mime="text/csv",
        )

        st.warning(
            "La aplicacion de medidas de mitigacion "
            "no implica la eliminacion completa "
            "de los riesgos."
        )

    with tab3:
        st.subheader("Model Card - SmartRecruit AI")

        model_card = {
            "Proyecto": "SmartRecruit AI",
            "Version": "1.0.0-academic",
            "Modelo": "Random Forest",
            "Finalidad": "Investigacion retrospectiva",
            "Poblacion": "Procesos de seleccion en desarrollo",
            "Variable objetivo":
                "Avance historico a entrevista o etapa posterior",
            "Variables predictivas": 8,
            "Periodo de test": "2025",
            "Procesos de test": test["rows"],
            "ROC-AUC": round(test["roc_auc"], 4),
            "Average Precision":
                round(test["average_precision"], 4),
            "Recall": round(test["recall"], 4),
            "F1": round(test["f1"], 4),
            "Aprobado para produccion": False,
        }

        st.dataframe(
            pd.DataFrame([
                {
                    "Campo": key,
                    "Valor": str(value),
                }
                for key, value in model_card.items()
            ]),
            hide_index=True,
            width="stretch",
        )

        left, right = st.columns(2)

        with left:
            st.markdown("### Usos permitidos")

            st.success(
                "Investigacion academica, "
                "evaluacion metodologica, "
                "analisis agregado y docencia."
            )

        with right:
            st.markdown("### Usos no permitidos")

            st.error(
                "Ranking de candidatos, "
                "rechazo automatizado, "
                "recomendaciones individuales "
                "y contratacion real."
            )

        st.download_button(
            "Descargar Model Card JSON",
            data=json.dumps(
                model_card,
                indent=2,
                ensure_ascii=False,
            ),
            file_name="smartrecruit_model_card.json",
            mime="application/json",
        )

    with tab4:
        st.subheader("Evaluacion de preparacion")

        criteria = pd.DataFrame([
            {
                "Criterio": "Pipeline reproducible",
                "Estado": "Documentado",
            },
            {
                "Criterio": "Evaluacion temporal",
                "Estado": "Realizada",
            },
            {
                "Criterio": "Comparacion con baseline",
                "Estado": "Realizada",
            },
            {
                "Criterio": "Interpretabilidad",
                "Estado": "Realizada",
            },
            {
                "Criterio": "Superioridad estadistica",
                "Estado": "No concluyente",
            },
            {
                "Criterio": "Validacion externa",
                "Estado": "Pendiente",
            },
            {
                "Criterio": "Auditoria de equidad",
                "Estado": "Pendiente",
            },
            {
                "Criterio": "Calibracion suficiente",
                "Estado": "No demostrada",
            },
            {
                "Criterio": "Auditoria legal independiente",
                "Estado": "Pendiente",
            },
        ])

        st.dataframe(
            criteria,
            hide_index=True,
            width="stretch",
        )

        a, b, c = st.columns(3)

        a.metric(
            "Recall en test",
            f'{test["recall"]:.2%}',
        )

        b.metric(
            "Mejora absoluta AP",
            f'{final["average_precision_absolute_improvement"]:.4f}',
        )

        c.metric(
            "Limite inferior IC 95%",
            f'{interval["lower_95"]:.4f}',
        )

        st.error(
            "Decision de gobernanza: NO-GO para "
            "produccion y decisiones de contratacion."
        )

        st.success(
            "GO para continuar la investigacion "
            "academica y la evaluacion metodologica."
        )

        st.subheader("Hoja de ruta futura")

        st.markdown(
            """
            1. Mejorar la calidad de las etiquetas.
            2. Obtener variables con trazabilidad temporal.
            3. Evaluar la calibracion del modelo.
            4. Realizar validacion externa independiente.
            5. Evaluar riesgos de equidad y privacidad.
            6. Establecer controles de supervision humana.
            """
        )

    st.divider()

    st.caption(
        "SmartRecruit AI | Responsible AI Governance "
        "| TFM 2026"
    )
