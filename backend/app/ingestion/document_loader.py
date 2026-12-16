from pathlib import Path
import fitz
from docx import Document


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def load_document(file_path: str) -> dict:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {extension}")

    if extension == ".pdf":
        text = load_pdf(path)
    elif extension == ".docx":
        text = load_docx(path)
    else:
        text = load_txt(path)

    if not text.strip():
        raise ValueError("Document contains no extractable text.")

    return {
        "filename": path.name,
        "file_type": extension,
        "text": text.strip(),
        "character_count": len(text),
    }


def load_pdf(path: Path) -> str:
    text = []

    with fitz.open(path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            page_text = page.get_text()
            if page_text.strip():
                text.append(
                    f"[Page {page_number}]\n{page_text}"
                )

    return "\n\n".join(text)


def load_docx(path: Path) -> str:
    document = Document(path)

    paragraphs = [
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    return "\n".join(paragraphs)


def load_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")
