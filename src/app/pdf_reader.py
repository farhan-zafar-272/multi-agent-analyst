"""Read text from PDF files, one page at a time."""

from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader


@dataclass(frozen=True)
class PageText:
    """The text of one page of a PDF."""

    page_number: int
    text: str


def read_pdf_pages(path: str | Path) -> list[PageText]:
    """Return the text of every page, numbered from 1."""
    pdf_path = Path(path)
    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    reader = PdfReader(pdf_path)
    pages: list[PageText] = []
    for number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        pages.append(PageText(page_number=number, text=text))
    return pages