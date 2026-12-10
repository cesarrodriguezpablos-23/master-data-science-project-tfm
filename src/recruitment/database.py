import sqlite3
from pathlib import Path
from contextlib import contextmanager


from src.paths import resolve_workspace


DB_PATH = (
    resolve_workspace()
    / "data"
    / "recruitment"
    / "talent_pool.db"
)


@contextmanager
def get_connection(db_path=DB_PATH):

    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def initialize_database(db_path=DB_PATH):

    with get_connection(db_path) as connection:

        connection.executescript("""
        CREATE TABLE IF NOT EXISTS candidates (
            candidate_id INTEGER PRIMARY KEY AUTOINCREMENT,
            display_name TEXT NOT NULL,
            professional_area TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS documents (
            document_id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            file_hash TEXT NOT NULL UNIQUE,
            uploaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (candidate_id)
                REFERENCES candidates(candidate_id)
                ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS document_pages (
            page_id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL,
            page_number INTEGER NOT NULL,
            extracted_text TEXT NOT NULL,
            UNIQUE (document_id, page_number),
            FOREIGN KEY (document_id)
                REFERENCES documents(document_id)
                ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS vacancies (
            vacancy_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            job_description TEXT NOT NULL,
            analysis_json TEXT NOT NULL DEFAULT '{}',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS vacancy_documents (
            vacancy_id INTEGER NOT NULL,
            document_id INTEGER NOT NULL,
            notes TEXT NOT NULL DEFAULT '',
            PRIMARY KEY (vacancy_id, document_id),
            FOREIGN KEY (vacancy_id)
                REFERENCES vacancies(vacancy_id)
                ON DELETE CASCADE,
            FOREIGN KEY (document_id)
                REFERENCES documents(document_id)
                ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_candidates_area
            ON candidates(professional_area);

        CREATE INDEX IF NOT EXISTS idx_documents_candidate
            ON documents(candidate_id);

        CREATE INDEX IF NOT EXISTS idx_pages_document
            ON document_pages(document_id);
        """)

    return Path(db_path)
