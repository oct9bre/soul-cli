"""Tests for inline tags rendering."""

from __future__ import annotations

from soul.render.inline import inline_to_text


def test_inline_effect_tag_renders() -> None:
    # Simulating inline tokens for [fade:duration=1.4;from=grey50;to=#3a3a3a]hello[/fade]
    class MockToken:
        type = "text"
        content = "[fade:duration=1.4;from=grey50;to=#3a3a3a]hello[/fade]"

    text = inline_to_text([MockToken()])
    assert text.plain == "hello"
    assert len(text.spans) > 0
