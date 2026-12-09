import json

from src.recruitment.database import (
    DB_PATH,
    get_connection,
    initialize_database,
)


def create_vacancy(
    title,
    description,
    analysis,
    db_path=DB_PATH,
):

    title = title.strip()
    description = description.strip()

    if not title or not description:
        raise ValueError("La vacante necesita titulo y descripcion.")

    initialize_database(db_path)

    with get_connection(db_path) as connection:

        cursor = connection.execute(
            """
            INSERT INTO vacancies (
                title,
                job_description,
                analysis_json
            )
            VALUES (?, ?, ?)
            """,
            (
                title,
                description,
                json.dumps(analysis, ensure_ascii=False),
            ),
        )

        return cursor.lastrowid


def list_vacancies(db_path=DB_PATH):

    initialize_database(db_path)

    with get_connection(db_path) as connection:

        rows = connection.execute(
            """
            SELECT
                vacancy_id,
                title,
                created_at
            FROM vacancies
            ORDER BY vacancy_id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]


def load_vacancy(vacancy_id, db_path=DB_PATH):

    initialize_database(db_path)

    with get_connection(db_path) as connection:

        row = connection.execute(
            """
            SELECT *
            FROM vacancies
            WHERE vacancy_id = ?
            """,
            (vacancy_id,),
        ).fetchone()

        if row is None:
            raise ValueError("Vacante no localizada.")

        result = dict(row)

        result["analysis"] = json.loads(
            result.pop("analysis_json")
        )

        return result


def associate_document(
    vacancy_id,
    document_id,
    notes="",
    db_path=DB_PATH,
):

    initialize_database(db_path)

    with get_connection(db_path) as connection:

        connection.execute(
            """
            INSERT INTO vacancy_documents (
                vacancy_id,
                document_id,
                notes
            )
            VALUES (?, ?, ?)
            ON CONFLICT(vacancy_id, document_id)
            DO UPDATE SET notes = excluded.notes
            """,
            (
                vacancy_id,
                document_id,
                notes.strip(),
            ),
        )


def list_vacancy_documents(
    vacancy_id,
    db_path=DB_PATH,
):

    initialize_database(db_path)

    with get_connection(db_path) as connection:

        rows = connection.execute(
            """
            SELECT
                vd.vacancy_id,
                vd.document_id,
                vd.notes,
                d.filename,
                c.candidate_id,
                c.display_name,
                c.professional_area
            FROM vacancy_documents vd
            JOIN documents d
                ON d.document_id = vd.document_id
            JOIN candidates c
                ON c.candidate_id = d.candidate_id
            WHERE vd.vacancy_id = ?
            ORDER BY vd.document_id
            """,
            (vacancy_id,),
        ).fetchall()

        return [dict(row) for row in rows]


def remove_document(
    vacancy_id,
    document_id,
    db_path=DB_PATH,
):

    initialize_database(db_path)

    with get_connection(db_path) as connection:

        cursor = connection.execute(
            """
            DELETE FROM vacancy_documents
            WHERE vacancy_id = ?
            AND document_id = ?
            """,
            (vacancy_id, document_id),
        )

        return cursor.rowcount > 0


def delete_vacancy(vacancy_id, db_path=DB_PATH):

    initialize_database(db_path)

    with get_connection(db_path) as connection:

        cursor = connection.execute(
            """
            DELETE FROM vacancies
            WHERE vacancy_id = ?
            """,
            (vacancy_id,),
        )

        return cursor.rowcount > 0
