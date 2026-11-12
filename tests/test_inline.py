from __future__ import annotations

from soul.parse import parse_markdown


def test_inline_styles_are_preserved():
    document = parse_markdown(
        "**bold** *em* `code` [link](https://example.com) plain"
    )
    text = document.blocks[0].text
    styles = {span.style for span in text.spans}

    assert "soul.strong" in styles
    assert "soul.em" in styles
    assert "soul.code_inline" in styles
    assert "soul.link" in styles
    assert text.plain == "bold em code link plain"


def test_nested_emphasis_keeps_both_styles():
    document = parse_markdown("***both***")
    styles = {span.style for span in document.blocks[0].text.spans}
    assert {"soul.strong", "soul.em"} <= styles


def test_softbreak_becomes_a_space():
    document = parse_markdown("one\ntwo")
    assert document.blocks[0].text.plain == "one two"
