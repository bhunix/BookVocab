from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Dict, Tuple

DEFAULT_LEVEL_MAPPING = {
    "cefr": {"a1": 1000, "a2": 2000, "b1": 3000, "b2": 5000, "c1": 8000, "c2": 12000},
    "exam": {"cet4": 4500, "cet6": 6000, "toefl": 8000, "ielts": 7000, "gre": 12000},
}


class DataManager:
    """Centralized configuration and data loading manager."""

    def __init__(self) -> None:
        self.workspace_root = Path(__file__).resolve().parent.parent
        self.embedded_data_dir = self.workspace_root / "data"
        self.user_config_dir = Path.home() / ".vocab_tool"

    def load_level_mapping(self) -> Dict[str, Dict[str, int]]:
        """Load built-in mapping and apply optional user override."""
        mapping = {
            "cefr": dict(DEFAULT_LEVEL_MAPPING["cefr"]),
            "exam": dict(DEFAULT_LEVEL_MAPPING["exam"]),
        }
        override_file = self.user_config_dir / "level_mapping.json"
        if override_file.exists():
            with override_file.open("r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                for key in ("cefr", "exam"):
                    if isinstance(loaded.get(key), dict):
                        for level, value in loaded[key].items():
                            mapping[key][str(level).lower()] = int(value)
        return mapping

    def load_word_ranks(self, explicit_path: str | None) -> Tuple[Dict[str, int], Path]:
        """Load word-rank dictionary with external-priority fallback strategy."""
        candidate = self._resolve_wordlist_path(explicit_path)
        if candidate.suffix.lower() == ".csv":
            ranks = self._load_csv_wordlist(candidate)
        else:
            ranks = self._load_txt_wordlist(candidate)
        if not ranks:
            raise ValueError(f"Wordlist is empty or invalid: {candidate}")
        return ranks, candidate

    def _resolve_wordlist_path(self, explicit_path: str | None) -> Path:
        if explicit_path:
            path = Path(explicit_path)
            if not path.exists():
                raise FileNotFoundError(f"Wordlist file does not exist: {path}")
            return path

        default_wordlist = self.embedded_data_dir / "coca_freq.csv"
        if default_wordlist.exists():
            return default_wordlist
        raise FileNotFoundError(f"No wordlist provided and default wordlist not found: {default_wordlist}")

    @staticmethod
    def _load_txt_wordlist(path: Path) -> Dict[str, int]:
        ranks: Dict[str, int] = {}
        with path.open("r", encoding="utf-8") as f:
            rank = 1
            for line in f:
                word = line.strip().lower()
                if not word or word.startswith("#"):
                    continue
                if word not in ranks:
                    ranks[word] = rank
                    rank += 1
        return ranks

    @staticmethod
    def _load_csv_wordlist(path: Path) -> Dict[str, int]:
        ranks: Dict[str, int] = {}
        with path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            next_rank = 1
            for row in reader:
                if not row:
                    continue
                word = row[0].strip().lower()
                if not word or word == "word":
                    continue
                if len(row) > 1 and row[1].strip().isdigit():
                    rank = int(row[1].strip())
                else:
                    rank = next_rank
                if word not in ranks:
                    ranks[word] = rank
                    next_rank = max(next_rank, rank + 1)
        return ranks

