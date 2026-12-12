"""Generate a separate synthetic validation dataset."""

import json
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "evaluacion_documental" / "holdout"
CV_DIR = OUTPUT / "cvs"

REQUIREMENTS = [
    "Python", "SQL", "AWS", "PySpark", "Docker",
    "Airflow", "Git", "ETL", "Kubernetes", "Java",
]

CASES = [
    {
        "id": "validation_01",
        "scenario": "English professional experience",
        "pages": [
            [
                "Developed data pipelines using Python.",
                "Designed SQL queries for analytics.",
                "Deployed applications on Amazon Web Services.",
                "Built distributed workflows with PySpark.",
                "Implemented Docker containers.",
                "Git and ETL.",
                "No experience with Java.",
            ],
        ],
        "expected": {
            "Python": [1], "SQL": [1], "AWS": [1],
            "PySpark": [1], "Docker": [1],
            "Git": [1], "ETL": [1],
        },
    },
    {
        "id": "validation_02",
        "scenario": "Tecnologias similares y limites de palabras",
        "pages": [
            [
                "Desarrollo frontend con JavaScript.",
                "Experiencia con MySQL.",
                "Procesamiento distribuido con Apache Spark.",
                "Competencias: Python y Git.",
                "Implementacion de servicios con Docker.",
                "Interes en aprender Airflow.",
            ],
        ],
        "expected": {
            "Python": [1],
            "Git": [1],
            "Docker": [1],
        },
    },
    {
        "id": "validation_03",
        "scenario": "Negaciones y experiencia de terceros",
        "pages": [
            [
                "Desarrollo de procesos con Python.",
                "SQL: conocimientos basicos.",
                "AWS: gestionado exclusivamente por mis companeros.",
                "Docker: nunca he usado esta tecnologia.",
                "Airflow: pendiente de aprender.",
                "Implementacion de procesos ETL.",
                "Competencias: Git.",
                "No he utilizado Kubernetes.",
            ],
        ],
        "expected": {
            "Python": [1], "SQL": [1],
            "ETL": [1], "Git": [1],
        },
    },
    {
        "id": "validation_04",
        "scenario": "Experiencia multipagina y contexto mixto",
        "pages": [
            [
                "Desarrollo de aplicaciones con Python.",
                "Competencias: SQL, Git y Docker.",
                "Implementacion de servicios en K8s.",
            ],
            [
                "Desarrollo de procesos con PySpark.",
                "Automatizacion de pipelines con Airflow.",
                "Construccion de procesos ETL.",
                "AWS: no dispongo de experiencia.",
                "Desarrollo con Java.",
            ],
        ],
        "expected": {
            "Python": [1], "SQL": [1],
            "Git": [1], "Docker": [1],
            "Kubernetes": [1], "PySpark": [2],
            "Airflow": [2], "ETL": [2], "Java": [2],
        },
    },
]


def main():
    CV_DIR.mkdir(parents=True, exist_ok=True)

    annotations = []

    for case in CASES:
        filename = f"{case['id']}.pdf"

        pdf = canvas.Canvas(
            str(CV_DIR / filename),
            pagesize=A4,
            invariant=1,
        )

        pdf.setTitle(case["id"])

        for number, lines in enumerate(case["pages"], start=1):
            pdf.setFont("Helvetica-Bold", 18)
            pdf.drawString(50, 790, "SMARTRECRUIT AI")

            pdf.setFont("Helvetica-Bold", 13)
            pdf.drawString(
                50, 760,
                f"Perfil ficticio - {case['id']}",
            )

            pdf.setFont("Helvetica", 11)
            pdf.drawString(50, 735, case["scenario"])

            y = 690

            for line in lines:
                pdf.drawString(50, y, line)
                y -= 25

            pdf.setFont("Helvetica", 9)
            pdf.drawString(
                50, 45,
                "Documento sintetico de validacion.",
            )
            pdf.drawRightString(545, 45, f"Pagina {number}")
            pdf.showPage()

        pdf.save()

        annotations.append({
            "id": case["id"],
            "filename": filename,
            "scenario": case["scenario"],
            "requirements": {
                term: {
                    "positive": term in case["expected"],
                    "pages": case["expected"].get(term, []),
                }
                for term in REQUIREMENTS
            },
        })

        print(
            f"{filename}: "
            f"{len(case['expected'])}/10 competencias esperadas"
        )

    ground_truth = {
        "dataset": "SmartRecruit AI synthetic holdout v1",
        "annotation_method": "manual_reference_before_execution",
        "requirements": REQUIREMENTS,
        "documents": annotations,
    }

    (OUTPUT / "ground_truth.json").write_text(
        json.dumps(ground_truth, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print("\nCV adicionales: 4")
    print("Combinaciones adicionales: 40")


if __name__ == "__main__":
    main()
