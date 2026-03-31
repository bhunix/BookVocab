from __future__ import annotations

from pathlib import Path

import fitz

from vocab_tool.cleaners.pdf_cleaner import clean_pdf_text
from vocab_tool.extractors.base import BaseExtractor


class PdfExtractor(BaseExtractor):
    """Extract text from PDF files via PyMuPDF."""

    def extract(self, file_path: Path) -> str:
        with fitz.open(file_path) as doc:
            if doc.needs_pass:
                raise ValueError("Encrypted PDF is not supported.")
            pages = [page.get_text("text") for page in doc]
        return clean_pdf_text("\n".join(pages))

