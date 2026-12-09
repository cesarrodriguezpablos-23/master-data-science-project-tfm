from io import BytesIO

from reportlab.pdfgen import canvas

from src.recruitment.database import DB_PATH
from src.recruitment.talent_pool import register_candidate


PROFILES = {
    "Tecnologia": [
        ("Data Engineer", "Python, SQL, PySpark, AWS, ETL"),
        ("Java Developer", "Java, Spring Boot, REST, PostgreSQL"),
        ("DevOps Engineer", "Docker, Kubernetes, Jenkins, Linux"),
    ],
    "Finanzas": [
        ("Contable", "Contabilidad, SAP, Excel, fiscalidad"),
        ("Controller", "Presupuestos, reporting, Power BI"),
        ("Analista financiero", "Valoracion, Excel, analisis financiero"),
    ],
    "Logistica": [
        ("Responsable de almacen", "SGA, inventarios, ERP"),
        ("Planificador logistico", "Transporte, rutas, distribucion"),
        ("Tecnico de compras", "Proveedores, SAP, negociacion"),
    ],
    "Recursos Humanos": [
        ("Recruiter", "Seleccion, entrevistas, LinkedIn, ATS"),
        ("HR Business Partner", "Gestion del talento, onboarding"),
        ("Tecnico de nominas", "Nominas, legislacion laboral, SAP"),
    ],
    "Marketing": [
        ("Especialista SEO", "SEO, SEM, Google Analytics"),
        ("Community Manager", "Redes sociales, contenidos, Canva"),
        ("Marketing Manager", "Campanas, estrategia, presupuestos"),
    ],
    "Comercial": [
        ("Account Manager", "CRM, negociacion, ventas B2B"),
        ("Sales Development", "Prospeccion, Salesforce, ventas"),
        ("Director comercial", "Estrategia comercial, equipos, KPIs"),
    ],
    "Ingenieria": [
        ("Ingeniero industrial", "AutoCAD, procesos, Lean Manufacturing"),
        ("Ingeniero mecanico", "SolidWorks, diseno mecanico, CAD"),
        ("Ingeniero de calidad", "ISO 9001, auditorias, calidad"),
    ],
    "Administracion": [
        ("Administrativo", "Excel, facturacion, documentacion"),
        ("Auxiliar administrativo", "Office, archivo, gestion documental"),
        ("Office Manager", "Organizacion, proveedores, presupuestos"),
    ],
    "Atencion al cliente": [
        ("Customer Success", "CRM, clientes, onboarding"),
        ("Agente de soporte", "Incidencias, Zendesk, comunicacion"),
        ("Responsable de soporte", "Equipos, SLA, gestion de incidencias"),
    ],
    "Operaciones": [
        ("Operations Manager", "Procesos, recursos, KPIs"),
        ("Project Manager", "Scrum, Jira, planificacion"),
        ("Business Analyst", "SQL, Power BI, requisitos de negocio"),
    ],
}


def create_demo_pdf(profile_id, role, skills, area):

    buffer = BytesIO()

    pdf = canvas.Canvas(
        buffer,
        invariant=1,
    )

    pdf.setTitle(f"Perfil ficticio {profile_id}")

    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(50, 780, f"Perfil ficticio {profile_id}")

    pdf.setFont("Helvetica", 10)
    pdf.drawString(
        50, 750,
        "DOCUMENTO FICTICIO - DEMOSTRACION ACADEMICA"
    )

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, 710, role)

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, 680, f"Area profesional: {area}")

    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(50, 630, "Competencias profesionales")

    pdf.setFont("Helvetica", 12)

    y = 600

    for skill in skills.split(","):
        pdf.drawString(60, y, "- " + skill.strip())
        y -= 25

    pdf.save()

    return buffer.getvalue()


def seed_demo_database(db_path=DB_PATH):

    created = 0
    duplicates = 0
    profile_id = 0

    for area, profiles in PROFILES.items():

        for role, skills in profiles:

            profile_id += 1

            identifier = f"{profile_id:03d}"

            content = create_demo_pdf(
                identifier,
                role,
                skills,
                area,
            )

            result = register_candidate(
                filename=f"CV_Demo_{identifier}.pdf",
                content=content,
                display_name=f"Demo {identifier} - {role}",
                professional_area=area,
                db_path=db_path,
            )

            if result["created"]:
                created += 1
            else:
                duplicates += 1

    return {
        "created": created,
        "duplicates": duplicates,
        "total": profile_id,
    }


if __name__ == "__main__":
    print(seed_demo_database())
