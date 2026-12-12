"""Generate synthetic CVs and manually defined reference annotations."""

import json
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "evaluacion_documental"
CV_DIR = OUTPUT / "cvs"

REQUIREMENTS = [
    "Python", "SQL", "AWS", "PySpark", "Docker",
    "Airflow", "Git", "ETL", "Kubernetes", "Java",
]

CASES = [
    {
        "id": "cv_01",
        "scenario": "Experiencia profesional explicita",
        "pages": [
            [
                "Desarrollo de pipelines con Python.",
                "Implementacion de consultas SQL.",
                "Diseno de arquitecturas en AWS.",
                "Desarrollo de procesos con PySpark.",
                "Implementacion de servicios con Docker.",
                "Automatizacion de workflows con Airflow.",
                "Mantenimiento de repositorios con Git.",
                "Construccion de procesos ETL.",
            ],
        ],
        "expected": {
            "Python": [1], "SQL": [1], "AWS": [1],
            "PySpark": [1], "Docker": [1], "Airflow": [1],
            "Git": [1], "ETL": [1],
        },
    },
    {
        "id": "cv_02",
        "scenario": "Competencias tecnicas enumeradas",
        "pages": [
            [
                "Competencias tecnicas:",
                "Python, SQL, AWS, PySpark.",
                "Docker, Airflow, Git.",
                "ETL.",
            ],
        ],
        "expected": {
            "Python": [1], "SQL": [1], "AWS": [1],
            "PySpark": [1], "Docker": [1], "Airflow": [1],
            "Git": [1], "ETL": [1],
        },
    },
    {
        "id": "cv_03",
        "scenario": "Negaciones e interes formativo",
        "pages": [
            [
                "Desarrollo de aplicaciones con Python.",
                "Competencias: SQL y Git.",
                "Sin experiencia en AWS.",
                "Interes en aprender Docker.",
                "No he utilizado Kubernetes.",
                "No tengo experiencia con Java.",
                "Airflow: actualmente aprendiendo.",
            ],
        ],
        "expected": {
            "Python": [1], "SQL": [1], "Git": [1],
        },
    },
    {
        "id": "cv_04",
        "scenario": "Sinonimos y abreviaturas",
        "pages": [
            [
                "Competencias: Python y SQL.",
                "Implementacion en Amazon Web Services.",
                "Desarrollo con Apache Spark mediante PySpark.",
                "Automatizacion de procesos de extraccion,",
                "transformacion y carga de datos.",
                "Implementacion de servicios en K8s.",
                "Control de versiones mediante Git.",
            ],
        ],
        "expected": {
            "Python": [1], "SQL": [1], "AWS": [1],
            "PySpark": [1], "ETL": [1],
            "Kubernetes": [1], "Git": [1],
        },
    },
    {
        "id": "cv_05",
        "scenario": "Contextos ambiguos y mixtos",
        "pages": [
            [
                "Desarrollo de aplicaciones con Python.",
                "SQL: conocimientos basicos.",
                "AWS era gestionado por otro departamento.",
                "Docker figura en los requisitos de mi puesto",
                "pero nunca lo he utilizado.",
                "Experiencia profesional con Git.",
                "No he trabajado con Kubernetes.",
                "Java: competencia tecnica.",
                "Airflow: tecnologia que utiliza mi equipo,",
                "sin participacion personal.",
            ],
        ],
        "expected": {
            "Python": [1], "SQL": [1],
            "Git": [1], "Java": [1],
        },
    },
    {
        "id": "cv_06",
        "scenario": "Evidencias distribuidas en varias paginas",
        "pages": [
            [
                "Desarrollo de pipelines con Python.",
                "Competencias: SQL y Git.",
            ],
            [
                "Implementacion de arquitecturas en AWS.",
                "Desarrollo de procesos con PySpark.",
                "Automatizacion de procesos ETL.",
            ],
            [
                "Implementacion de servicios con Docker.",
                "Automatizacion de workflows con Airflow.",
                "Desarrollo de nuevos pipelines con Python.",
                "Sin experiencia en Kubernetes.",
            ],
        ],
        "expected": {
            "Python": [1, 3], "SQL": [1], "Git": [1],
            "AWS": [2], "PySpark": [2], "ETL": [2],
            "Docker": [3], "Airflow": [3],
        },
    },
]


def main():
    CV_DIR.mkdir(parents=True, exist_ok=True)

    annotations = []

    for case in CASES:
        filename = f"{case['id']}.pdf"
        path = CV_DIR / filename

        pdf = canvas.Canvas(
            str(path),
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
                f"Perfil ficticio - {case['id'].upper()}",
            )

            pdf.setFont("Helvetica", 11)
            pdf.drawString(50, 735, case["scenario"])

            pdf.line(50, 720, 545, 720)

            y = 690

            for line in lines:
                pdf.drawString(50, y, line)
                y -= 25

            pdf.setFont("Helvetica", 9)
            pdf.drawString(
                50, 45,
                "Documento sintetico para evaluacion academica.",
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
            f"{len(case['pages'])} pagina(s) | "
            f"{len(case['expected'])}/10 competencias esperadas"
        )

    ground_truth = {
        "dataset": "SmartRecruit AI synthetic CV benchmark v1",
        "annotation_method": "manual_reference_before_execution",
        "requirements": REQUIREMENTS,
        "documents": annotations,
    }

    (OUTPUT / "ground_truth.json").write_text(
        json.dumps(
            ground_truth,
            indent=2,
            ensure_ascii=False,
        ) + "\n",
        encoding="utf-8",
    )

    print("\nCV ficticios generados: 6")
    print("Combinaciones anotadas: 60")
    print("Ground truth guardado correctamente.")


if __name__ == "__main__":
    main()
