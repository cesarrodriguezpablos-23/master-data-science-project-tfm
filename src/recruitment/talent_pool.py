import hashlib

from src.recruitment.database import (
    DB_PATH,
    get_connection,
    initialize_database,
)

from src.recruitment.pdf_reader import (
    read_resume,
    ResumeDocument,
    DocumentPage,
)

from src.recruitment.evidence import normalize


def register_candidate(
    filename,
    content,
    display_name=None,
    professional_area="",
    db_path=DB_PATH,
):
    document = read_resume(filename, content)
    file_hash = hashlib.sha256(content).hexdigest()

    initialize_database(db_path)

    with get_connection(db_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        existing = connection.execute("""
            SELECT candidate_id, document_id
            FROM documents
            WHERE file_hash = ?
        """, (file_hash,)).fetchone()

        if existing:
            return {
                "candidate_id": existing["candidate_id"],
                "document_id": existing["document_id"],
                "created": False,
            }

        name = (display_name or "").strip()

        if not name:
            name = filename.rsplit(".", 1)[0]

        cursor = connection.execute("""
            INSERT INTO candidates (
                display_name,
                professional_area
            )
            VALUES (?, ?)
        """, (name, professional_area.strip()))

        candidate_id = cursor.lastrowid

        cursor = connection.execute("""
            INSERT INTO documents (
                candidate_id,
                filename,
                file_hash
            )
            VALUES (?, ?, ?)
        """, (candidate_id, filename, file_hash))

        document_id = cursor.lastrowid

        connection.executemany("""
            INSERT INTO document_pages (
                document_id,
                page_number,
                extracted_text
            )
            VALUES (?, ?, ?)
        """, [
            (document_id, page.number, page.text)
            for page in document.pages
        ])

        return {
            "candidate_id": candidate_id,
            "document_id": document_id,
            "created": True,
        }


def list_candidates(db_path=DB_PATH):

    initialize_database(db_path)

    with get_connection(db_path) as connection:

        rows = connection.execute("""
            SELECT
                c.candidate_id,
                c.display_name,
                c.professional_area,
                c.created_at,
                COUNT(d.document_id) AS document_count
            FROM candidates c
            LEFT JOIN documents d
                ON c.candidate_id = d.candidate_id
            GROUP BY c.candidate_id
            ORDER BY c.candidate_id
        """).fetchall()

        return [dict(row) for row in rows]


def list_documents(db_path=DB_PATH):

    initialize_database(db_path)

    with get_connection(db_path) as connection:

        rows = connection.execute("""
            SELECT
                d.document_id,
                d.candidate_id,
                d.filename,
                c.display_name,
                c.professional_area,
                d.uploaded_at
            FROM documents d
            JOIN candidates c
                ON d.candidate_id = c.candidate_id
            ORDER BY d.document_id
        """).fetchall()

        return [dict(row) for row in rows]


def load_document(document_id, db_path=DB_PATH):

    initialize_database(db_path)

    with get_connection(db_path) as connection:

        document = connection.execute("""
            SELECT filename
            FROM documents
            WHERE document_id = ?
        """, (document_id,)).fetchone()

        if document is None:
            raise ValueError("Documento no encontrado.")

        pages = connection.execute("""
            SELECT page_number, extracted_text
            FROM document_pages
            WHERE document_id = ?
            ORDER BY page_number
        """, (document_id,)).fetchall()

        return ResumeDocument(
            filename=document["filename"],
            pages=tuple(
                DocumentPage(
                    number=page["page_number"],
                    text=page["extracted_text"],
                )
                for page in pages
            ),
        )


def search_documents(query, db_path=DB_PATH):

    query = normalize(query)

    if not query:
        return []

    initialize_database(db_path)

    with get_connection(db_path) as connection:

        rows = connection.execute("""
            SELECT
                d.document_id,
                d.filename,
                c.display_name,
                c.professional_area,
                p.page_number,
                p.extracted_text
            FROM document_pages p
            JOIN documents d
                ON p.document_id = d.document_id
            JOIN candidates c
                ON d.candidate_id = c.candidate_id
            ORDER BY d.document_id, p.page_number
        """).fetchall()

    results = []

    for row in rows:

        text = normalize(row["extracted_text"])

        if query in text:
            results.append(dict(row))

    return results


def delete_candidate(candidate_id, db_path=DB_PATH):

    initialize_database(db_path)

    with get_connection(db_path) as connection:

        cursor = connection.execute("""
            DELETE FROM candidates
            WHERE candidate_id = ?
        """, (candidate_id,))

        return cursor.rowcount > 0
