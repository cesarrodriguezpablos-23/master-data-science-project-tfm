"""SmartRecruit AI - Streamlit application."""

import sys
from pathlib import Path

import streamlit as st


ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.data_loader import load_all_reports, ASSETS_DIR
from app.components import overview, data_analysis, machine_learning, interpretability, responsible_ai, talent_pool, recruitment_copilot


st.set_page_config(
    page_title="SmartRecruit AI",
    page_icon="SR",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main():
    css_path = ASSETS_DIR / "styles.css"

    if css_path.is_file():
        css = css_path.read_text(encoding="utf-8-sig")
        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True,
        )

    with st.sidebar:
        st.title("SmartRecruit AI")
        st.caption("RESEARCH & RECRUITMENT")

        st.divider()

        page = st.radio(
            "Navegacion",
            [
                "Vision general",
                "Analisis de datos",
                "Machine Learning",
                "Interpretabilidad",
                "IA responsable",
                "Asistente de seleccion",
                "Talent Pool",
            ],
        )

        st.divider()

        st.markdown("**Proyecto academico**")
        st.caption("Master en Data Science & AI")
        st.caption("TFM 2026")

        st.info("Uso exclusivo de investigacion.")

        st.markdown(
            "[Repositorio GitHub]"
            "(https://github.com/cesarrodriguezpablos-23/"
            "master-data-science-project-tfm)"
        )

    st.info(
        "Distribucion publica de SmartRecruit AI. "
        "Uso exclusivo de investigacion academica. "
        "No aprobado para decisiones de contratacion."
    )

    reports = {}

    if page not in ("Asistente de seleccion", "Talent Pool"):
        try:
            reports = load_all_reports()
        except (OSError, ValueError):
            st.title(page)
            st.warning(
                "Los informes cientificos no se incluyen "
                "en la distribucion publica."
            )
            st.info(
                "Configure un espacio de trabajo autorizado "
                "con los recursos de investigacion necesarios."
            )
            st.stop()

    if page == "Vision general":
        overview.render(reports)
    elif page == "Analisis de datos":
        data_analysis.render(reports)
    elif page == "Machine Learning":
        machine_learning.render(reports)
    elif page == "Interpretabilidad":
        interpretability.render(reports)
    elif page == "IA responsable":
        responsible_ai.render(reports)
    elif page == "Asistente de seleccion":
        recruitment_copilot.render()
    elif page == "Talent Pool":
        talent_pool.render()
    else:
        st.title(page)
        st.info("Modulo en desarrollo.")

    st.markdown(
        """
        <div class="footer">
            SmartRecruit AI | TFM Data Science &amp; AI |
            2026 | Prototipo de investigacion academica
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
