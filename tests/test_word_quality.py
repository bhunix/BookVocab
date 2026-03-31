from __future__ import annotations

import argparse
from pathlib import Path

import fitz

from vocab_tool.main import run
from vocab_tool.processors.filter import WordFilter
from vocab_tool.processors.tokenizer import Tokenizer
from vocab_tool.processors.word_quality import (
    is_structural_garbage,
    should_drop_short_lemma,
    should_drop_unknown_lemma,
)


def test_structural_garbage_detects_noise() -> None:
    assert is_structural_garbage("cccccc") is True
    assert is_structural_garbage("xxxyyy") is True
    assert is_structural_garbage("hello") is False





def test_ranked_short_noise_filtered_in_wordfilter_pipeline() -> None:
    tokens = Tokenizer().tokenize_with_case("foo op hdl hello")
    filt = WordFilter(
        word_ranks={"foo": 10, "op": 11, "hdl": 12, "hello": 13},
        use_wordnet=False,
    )
    filt.stop_words = set()
    out = filt.filter_tokens(tokens)
    lemmas = [t.lemma for t in out]
    assert "foo" not in lemmas and "op" not in lemmas and "hdl" not in lemmas
    assert "hello" in lemmas

def test_drop_all_single_letter_tokens_even_if_in_wordlist() -> None:
    tokens = Tokenizer().tokenize_with_case("a i x hello")
    filt = WordFilter(word_ranks={"a": 1, "i": 2, "x": 3, "hello": 4}, use_wordnet=False)
    filt.stop_words = set()
    out = filt.filter_tokens(tokens)
    lemmas = [t.lemma for t in out]
    assert "a" not in lemmas and "i" not in lemmas and "x" not in lemmas
    assert "hello" in lemmas


def test_ranked_short_noise_words_are_filtered() -> None:
    assert should_drop_short_lemma("foo", use_wordnet=False, logger=None) is True
    assert should_drop_short_lemma("op", use_wordnet=False, logger=None) is True
    assert should_drop_short_lemma("hdl", use_wordnet=False, logger=None) is True


def test_ranked_short_common_words_are_kept() -> None:
    assert should_drop_short_lemma("in", use_wordnet=False, logger=None) is False
    assert should_drop_short_lemma("is", use_wordnet=False, logger=None) is False
    assert should_drop_short_lemma("to", use_wordnet=False, logger=None) is False

def test_wordnet_drops_writeif() -> None:
    assert should_drop_unknown_lemma("writeif", use_wordnet=True, logger=None) is True


def test_wordnet_keeps_obscure() -> None:
    assert should_drop_unknown_lemma("obscure", use_wordnet=True, logger=None) is False


def test_wordnet_off_keeps_writeif() -> None:
    assert should_drop_unknown_lemma("writeif", use_wordnet=False, logger=None) is False


def test_integration_txt_garbage_filtered(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parent.parent
    inp = root / "test_data" / "input_garbage.txt"
    wl = root / "test_data" / "wordlist_garbage_test.txt"
    out = tmp_path / "out"
    args = argparse.Namespace(
        input=str(inp),
        format="txt",
        wordlist=str(wl),
        vocab=100,
        level=None,
        cefr=None,
        top=20,
        output=str(out),
        csv=False,
        verbose=False,
        no_wordnet=False,
    )
    assert run(args) == 0
    lines = (out / "input_garbage_vocabulary.txt").read_text(encoding="utf-8").strip().splitlines()
    assert "cccccc" not in lines and "xxxyyy" not in lines and "writeif" not in lines
    assert "hello" in lines and "obscure" in lines
    assert "a" not in lines and "i" not in lines and "x" not in lines


def test_integration_pdf_garbage_filtered(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parent.parent
    wl = root / "test_data" / "wordlist_garbage_test.txt"
    pdf_path = tmp_path / "garbage.pdf"
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "a i x hello cccccc xxxyyy writeif obscure")
    doc.save(pdf_path)
    doc.close()

    out = tmp_path / "out_pdf"
    args = argparse.Namespace(
        input=str(pdf_path),
        format="pdf",
        wordlist=str(wl),
        vocab=100,
        level=None,
        cefr=None,
        top=20,
        output=str(out),
        csv=False,
        verbose=False,
        no_wordnet=False,
    )
    assert run(args) == 0
    lines = (out / "garbage_vocabulary.txt").read_text(encoding="utf-8").strip().splitlines()
    assert "cccccc" not in lines and "xxxyyy" not in lines and "writeif" not in lines
    assert "hello" in lines and "obscure" in lines
    assert "a" not in lines and "i" not in lines and "x" not in lines


def test_no_wordnet_includes_writeif(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parent.parent
    inp = root / "test_data" / "input_garbage.txt"
    wl = root / "test_data" / "wordlist_garbage_test.txt"
    out = tmp_path / "out"
    args = argparse.Namespace(
        input=str(inp),
        format="txt",
        wordlist=str(wl),
        vocab=100,
        level=None,
        cefr=None,
        top=20,
        output=str(out),
        csv=False,
        verbose=False,
        no_wordnet=True,
    )
    assert run(args) == 0
    lines = (out / "input_garbage_vocabulary.txt").read_text(encoding="utf-8").strip().splitlines()
    assert "writeif" in lines
