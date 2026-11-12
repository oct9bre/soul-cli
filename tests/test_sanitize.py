from __future__ import annotations

from soul.sanitize import clean_source


def test_ansi_escape_sequences_are_neutralised():
    cleaned = clean_source("hello \x1b[31mred\x1b[0m world")
    assert "\x1b" not in cleaned
    assert "hello" in cleaned
    assert "world" in cleaned


def test_newlines_and_tabs_survive():
    assert clean_source("one\n\ttwo\n") == "one\n\ttwo\n"


def test_crlf_is_normalised():
    assert clean_source("one\r\ntwo\rthree") == "one\ntwo\nthree"


def test_unicode_is_preserved():
    original = "café — █ — 記憶"
    assert clean_source(original) == original
