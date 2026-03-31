from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Iterable


class BaseExporter(ABC):
    """Abstract exporter contract."""

    @abstractmethod
    def export(self, words: Iterable[str], output_file: Path) -> None:
        """Export content into output file."""

