from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path


class BaseExtractor(ABC):
    """Abstract text extractor interface."""

    @abstractmethod
    def extract(self, file_path: Path) -> str:
        """Extract and return text from a source file."""

