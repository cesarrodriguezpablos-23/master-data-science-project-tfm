"""Local PDF text extraction for SmartRecruit AI."""

from dataclasses import dataclass
from io import BytesIO

from pypdf import PdfReader


MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_PAGES = 20


@dataclass(frozen=True)
class DocumentPage:
    number: int
    text: str


@dataclass(frozen=True)
class ResumeDocument:
    filename: str
    pages: tuple[DocumentPage, ...]

    @property
    def text(self) -> str:
        return "\n".join(page.text for page in self.pages)

    @property
    def page_count(self) -> int:
        return len(self.pages)


def read_resume(filename: str, content: bytes) -> ResumeDocument:
    """Extract text locally without storing the uploaded PDF."""

    if not filename.lower().endswith(".pdf"):
        raise ValueError("Solo se admiten archivos PDF.")

    if not content:
        raise ValueError("El archivo esta vacio.")

    if len(content) > MAX_FILE_SIZE:
        raise ValueError("El archivo supera el limite de 10 MB.")

    try:
        reader = PdfReader(BytesIO(content))

        if reader.is_encrypted:
            raise ValueError("No se admiten PDF protegidos.")

        if len(reader.pages) > MAX_PAGES:
            raise ValueError("El PDF supera el limite de 20 paginas.")

        pages = tuple(
            DocumentPage(
                number=index,
                text=(page.extract_text() or "").strip(),
            )
            for index, page in enumerate(reader.pages, start=1)
        )

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(
            "No se pudo procesar el documento PDF."
        ) from error

    if not any(page.text for page in pages):
        raise ValueError(
            "El PDF no contiene texto extraible. "
            "Puede tratarse de un documento escaneado."
        )

    return ResumeDocument(
        filename=filename,
        pages=pages,
    )
