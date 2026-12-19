"""Parsing: Markdown and Soul directives."""

from __future__ import annotations

from typing import Any

from soul.parse.directives import MarkupError

__all__ = ["MarkupError", "parse_markdown"]


def __getattr__(name: str) -> Any:
    """Import the Markdown parser lazily.

    `soul.render.inline` needs the directive helpers, and `soul.parse.markdown`
    needs the inline renderer. Importing the parser eagerly here closes that
    loop and makes `import soul.render` fail depending on import order.
    """
    if name == "parse_markdown":
        from soul.parse.markdown import parse_markdown

        return parse_markdown
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
