from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable

from vocab_tool.exporters.base import BaseExporter


class CsvExporter(BaseExporter):
    """Export words as one-column CSV."""

    def export(self, words: Iterable[str], output_file: Path) -> None:
        with output_file.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["word"])
            for word in words:
                writer.writerow([word])

