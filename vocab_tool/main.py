from __future__ import annotations

import argparse
from pathlib import Path

from vocab_tool.analyzers.frequency import count_frequencies
from vocab_tool.analyzers.ranker import rank_unknown_words
from vocab_tool.data_manager import DataManager
from vocab_tool.exporters.csv_exporter import CsvExporter
from vocab_tool.exporters.txt_exporter import TxtExporter
from vocab_tool.extractors.pdf_extractor import PdfExtractor
from vocab_tool.extractors.txt_extractor import TxtExtractor
from vocab_tool.processors.filter import WordFilter
from vocab_tool.processors.known_words import classify_words
from vocab_tool.processors.tokenizer import Tokenizer
from vocab_tool.utils.logger import get_logger
from vocab_tool.utils.vocab_mapper import resolve_vocab_size


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Extract unknown words from English books.")
    parser.add_argument("input", type=str, help="Input file path (.txt or .pdf)")
    parser.add_argument("--format", choices=("txt", "pdf"), help="Input format override")
    parser.add_argument("--wordlist", type=str, help="Wordlist path (.txt or .csv)")
    parser.add_argument("--vocab", type=int, help="Vocabulary size (highest priority)")
    parser.add_argument("--level", type=str, help="Exam level: cet4,cet6,toefl,ielts,gre")
    parser.add_argument("--cefr", type=str, help="CEFR level: a1,a2,b1,b2,c1,c2")
    parser.add_argument("--top", type=int, default=0, help="Maximum number of unknown words")
    parser.add_argument("--output", type=str, default=".", help="Output directory")
    parser.add_argument("--csv", action="store_true", help="Generate CSV output")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logs")
    parser.add_argument(
        "--no-wordnet",
        action="store_true",
        help="Do not use WordNet to filter unknown lemmas (structural filter still applies)",
    )
    return parser


def _pick_extractor(input_path: Path, forced_format: str | None):
    fmt = (forced_format or input_path.suffix.lstrip(".")).lower()
    if fmt == "txt":
        return TxtExtractor()
    if fmt == "pdf":
        return PdfExtractor()
    raise ValueError(f"Unsupported input format: {fmt}")


def run(args: argparse.Namespace) -> int:
    logger = get_logger(args.verbose)
    data_manager = DataManager()
    input_path = Path(args.input)
    if not input_path.exists():
        logger.error("Input file does not exist: %s", input_path)
        return 2

    mapping = data_manager.load_level_mapping()
    vocab_size, source, notes = resolve_vocab_size(args.vocab, args.level, args.cefr, mapping)
    for note in notes:
        logger.warning(note)

    word_ranks, wordlist_source = data_manager.load_word_ranks(args.wordlist)
    logger.info("Wordlist loaded from: %s", wordlist_source)

    extractor = _pick_extractor(input_path, args.format)
    text = extractor.extract(input_path)
    if not text.strip():
        logger.error("No extractable text found in input file.")
        return 3

    tokenizer = Tokenizer()
    token_items = tokenizer.tokenize_with_case(text)

    word_filter = WordFilter(word_ranks=word_ranks, logger=logger, use_wordnet=not getattr(args, "no_wordnet", False))
    filtered_tokens = word_filter.filter_tokens(token_items)
    lemmas = [item.lemma for item in filtered_tokens]
    total_tokens = len(lemmas)

    _, unknown_words = classify_words(lemmas, word_ranks, vocab_size)
    unknown_counts = count_frequencies(unknown_words)
    ranked = rank_unknown_words(unknown_counts, word_ranks)
    if args.top and args.top > 0:
        ranked = ranked[: args.top]

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = input_path.stem
    out_words = output_dir / f"{stem}_vocabulary.txt"
    out_report = output_dir / f"{stem}_report.txt"
    out_csv = output_dir / f"{stem}_vocabulary.csv"

    TxtExporter().export([w.word for w in ranked], out_words)
    if args.csv:
        CsvExporter().export([w.word for w in ranked], out_csv)

    unknown_total = sum(w.count for w in ranked)
    coverage = (unknown_total / total_tokens * 100.0) if total_tokens else 0.0
    report = [
        f"input={input_path}",
        f"wordlist_source={wordlist_source}",
        f"vocab_size={vocab_size}",
        f"vocab_source={source}",
        f"total_tokens={total_tokens}",
        f"unknown_unique={len(ranked)}",
        f"unknown_total_occurrences={unknown_total}",
        f"unknown_coverage_percent={coverage:.2f}",
        f"output_words={out_words}",
    ]
    if args.csv:
        report.append(f"output_csv={out_csv}")
    TxtExporter().export(report, out_report)

    logger.info("Unknown words exported to: %s", out_words)
    logger.info("Report exported to: %s", out_report)
    return 0


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return run(args)
    except Exception as exc:  # pragma: no cover - safety net for CLI use
        logger = get_logger(args.verbose)
        logger.error("Execution failed: %s", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

