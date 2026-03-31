from __future__ import annotations

import argparse
from pathlib import Path

import fitz

from vocab_tool.analyzers.ranker import rank_unknown_words
from vocab_tool.data_manager import DataManager
from vocab_tool.extractors.pdf_extractor import PdfExtractor
from vocab_tool.extractors.txt_extractor import TxtExtractor
from vocab_tool.main import run
from vocab_tool.processors.filter import WordFilter
from vocab_tool.processors.known_words import classify_words
from vocab_tool.processors.tokenizer import Tokenizer
from vocab_tool.utils.vocab_mapper import resolve_vocab_size

from test_source_validity import assert_vocab_traceable_to_source


def test_t01_txt_parse(tmp_path: Path) -> None:
    p = tmp_path / "a.txt"
    p.write_text("hello\n\nworld\n", encoding="utf-8")
    text = TxtExtractor().extract(p)
    assert "hello" in text and "world" in text


def test_t02_pdf_parse(tmp_path: Path) -> None:
    p = tmp_path / "a.pdf"
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Page 1\nHeader\nHello reader")
    doc.save(p)
    doc.close()
    text = PdfExtractor().extract(p)
    assert "Hello reader" in text


def test_t03_vocab_priority() -> None:
    mapping = DataManager().load_level_mapping()
    val, source, notes = resolve_vocab_size(5000, "cet6", "b2", mapping)
    assert val == 5000 and source == "vocab" and notes


def test_t04_wordlist_load(tmp_path: Path) -> None:
    txt = tmp_path / "w.txt"
    txt.write_text("apple\nbanana\n", encoding="utf-8")
    csv = tmp_path / "w.csv"
    csv.write_text("word,rank\ncat,2\ndog,3\n", encoding="utf-8")
    dm = DataManager()
    t, _ = dm.load_word_ranks(str(txt))
    c, _ = dm.load_word_ranks(str(csv))
    assert t["apple"] == 1 and c["cat"] == 2


def test_t04b_default_wordlist_is_data_coca_freq_csv() -> None:
    dm = DataManager()
    _, source = dm.load_word_ranks(None)
    assert source == dm.embedded_data_dir / "coca_freq.csv"


def test_t05_known_word_rule() -> None:
    words = {"a": 1, "b": 5000, "c": 5001}
    known, unknown = classify_words(["a", "b", "c"], words, 5000)
    assert "a" in known and "b" in known and unknown == ["c"]


def test_t06_lemmatization() -> None:
    tokens = Tokenizer().tokenize_with_case("running better")
    lemmas = [x.lemma for x in tokens]
    assert "good" in lemmas


def test_t06b_no_derivational_jump_for_content() -> None:
    tokens = Tokenizer().tokenize_with_case("content")
    lemmas = [x.lemma for x in tokens]
    assert lemmas == ["content"]


def test_t07_proper_noun_filter() -> None:
    tks = Tokenizer().tokenize_with_case("John runs")
    filtered = WordFilter(word_ranks={"run": 10}).filter_tokens(tks)
    lows = [x.lower for x in filtered]
    assert "john" not in lows


def test_t08_sorting_rules() -> None:
    ranked = rank_unknown_words({"apple": 2, "zoo": 2, "bird": 3}, {"apple": 10, "zoo": 20})
    assert ranked[0].word == "bird"
    assert ranked[1].word == "apple"


def test_t09_txt_output_format(tmp_path: Path) -> None:
    inp = tmp_path / "in.txt"
    inp.write_text("alpha beta beta", encoding="utf-8")
    out = tmp_path / "out"
    args = argparse.Namespace(
        input=str(inp),
        format="txt",
        wordlist=None,
        vocab=1,
        level=None,
        cefr=None,
        top=10,
        output=str(out),
        csv=False,
        verbose=False,
    )
    code = run(args)
    txt = (out / "in_vocabulary.txt").read_text(encoding="utf-8").strip().splitlines()
    assert code == 0
    assert all(line.isalpha() for line in txt)
    assert_vocab_traceable_to_source(out / "in_vocabulary.txt", inp, "txt")


def test_t10_top_limit(tmp_path: Path) -> None:
    inp = tmp_path / "in.txt"
    inp.write_text("alpha beta gamma delta", encoding="utf-8")
    out = tmp_path / "out"
    args = argparse.Namespace(
        input=str(inp),
        format="txt",
        wordlist=None,
        vocab=0,
        level=None,
        cefr=None,
        top=2,
        output=str(out),
        csv=False,
        verbose=False,
    )
    run(args)
    lines = (out / "in_vocabulary.txt").read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) <= 2
    assert_vocab_traceable_to_source(out / "in_vocabulary.txt", inp, "txt")


def test_t11_missing_input() -> None:
    args = argparse.Namespace(
        input="not_exists.txt",
        format="txt",
        wordlist=None,
        vocab=0,
        level=None,
        cefr=None,
        top=0,
        output=".",
        csv=False,
        verbose=False,
    )
    assert run(args) == 2


def test_t12_missing_wordlist(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    dm = DataManager()
    dm.embedded_data_dir = tmp_path / "no_data"
    try:
        dm.load_word_ranks(None)
        assert False, "should fail"
    except FileNotFoundError:
        assert True


def test_repo_sample_input_txt_vocab_from_source(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parent.parent
    inp = root / "data" / "sample_input.txt"
    out = tmp_path / "out"
    args = argparse.Namespace(
        input=str(inp),
        format="txt",
        wordlist=None,
        vocab=3000,
        level=None,
        cefr=None,
        top=0,
        output=str(out),
        csv=True,
        verbose=False,
    )
    assert run(args) == 0
    assert_vocab_traceable_to_source(out / "sample_input_vocabulary.txt", inp, "txt")
    assert_vocab_traceable_to_source(out / "sample_input_vocabulary.csv", inp, "txt")


def test_repo_sample_input_pdf_vocab_from_source(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parent.parent
    inp = root / "data" / "sample_input.pdf"
    out = tmp_path / "out_pdf"
    args = argparse.Namespace(
        input=str(inp),
        format="pdf",
        wordlist=None,
        vocab=3000,
        level=None,
        cefr=None,
        top=0,
        output=str(out),
        csv=False,
        verbose=False,
    )
    assert run(args) == 0
    assert_vocab_traceable_to_source(out / "sample_input_vocabulary.txt", inp, "pdf")

