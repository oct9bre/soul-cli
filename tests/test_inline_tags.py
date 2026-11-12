"""Tests for inline effect tags like [fade:duration=1.4;from=grey50;to=#3a3a3a]...[/fade]."""

from __future__ import annotations

from soul.parse.directives import parse_inline_tag, KNOWN_DIRECTIVES


def test_parse_inline_tag_basic() -> None:
    tag = parse_inline_tag("fade", "duration=1.4;from=grey50;to=#3a3a3a")
    assert tag.name == "fade"
    assert tag.options["duration"] == "1.4"
    assert tag.options["from"] == "grey50"
    assert tag.options["to"] == "#3a3a3a"


def test_parse_inline_tag_no_options() -> None:
    tag = parse_inline_tag("reveal", "")
    assert tag.name == "reveal"
    assert tag.options == {}
