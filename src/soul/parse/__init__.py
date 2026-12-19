"""Parsing: Markdown and Soul directives."""

from __future__ import annotations

from soul.parse.directives import MarkupError
from soul.parse.markdown import parse_markdown

__all__ = ["MarkupError", "parse_markdown"]
