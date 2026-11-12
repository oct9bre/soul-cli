"""Markdown inline spans to `rich.text.Text`, using semantic style names."""

from __future__ import annotations

import re
from typing import Iterable, Sequence

from rich.text import Text
from soul.parse.directives import (
    KNOWN_DIRECTIVES,
    parse_inline_tag,
    validate_directive,
    INLINE_TAG_RE as _INLINE_TAG_RE,
)

_STYLE_BY_TOKEN = {
    "em_open": "soul.em",
    "strong_open": "soul.strong",
    "link_open": "soul.link",
}

_INLINE_TAG_RE = re.compile(r"\[([a-zA-Z][\w-]*)(?::([^\]]+))?\](.*?)\[/\1\]", re.DOTALL)


def _pop_style(stack: list[str], style: str) -> None:
    for index in range(len(stack) - 1, -1, -1):
        if stack[index] == style:
            del stack[index]
            return


def _append(text: Text, content: str, styles: Sequence[str]) -> None:
    if not content:
        return
    start = len(text.plain)
    text.append(content)
    end = len(text.plain)
    for style in styles:
        text.stylize(style, start, end)


def _append_parsed_text(target_text: Text, content: str, styles: Sequence[str]) -> None:
    if not content:
        return
    # Check for inline tags like [fade:duration=1.4]...[/fade]
    pos = 0
    for match in _INLINE_TAG_RE.finditer(content):
        start, end = match.span()
        if start > pos:
            _append(target_text, content[pos:start], styles)
        tag_name = match.group(1)
        params = match.group(2) or ""
        inner_content = match.group(3)
        
        # If it's a known directive, we can parse/validate or attach metadata/style
        if tag_name in KNOWN_DIRECTIVES:
            try:
                directive = parse_inline_tag(tag_name, params)
                validate_directive(directive)
            except Exception:
                pass
        
        # Render the inner text with a custom style tag or meta if needed,
        # or treat inner content as styled text with active effect metadata
        _append(target_text, inner_content, [*styles, f"soul.{tag_name}"])
        pos = end
    if pos < len(content):
        _append(target_text, content[pos:], styles)


def inline_to_text(children: Iterable[object] | None) -> Text:
    """Flatten Markdown inline tokens into styled text.

    Only CommonMark inline constructs are handled. Anything unexpected becomes
    plain text rather than disappearing or crashing.
    """
    text = Text()
    styles: list[str] = []

    for token in children or ():
        kind = getattr(token, "type", "")
        content = getattr(token, "content", "")

        if kind == "text":
            _append_parsed_text(text, content, styles)
        elif kind == "code_inline":
            _append(text, content, [*styles, "soul.code_inline"])
        elif kind in _STYLE_BY_TOKEN:
            styles.append(_STYLE_BY_TOKEN[kind])
        elif kind in ("em_close", "strong_close", "link_close"):
            _pop_style(styles, _STYLE_BY_TOKEN[kind.replace("_close", "_open")])
        elif kind == "softbreak":
            text.append(" ")
        elif kind == "hardbreak":
            text.append("\n")
        elif kind == "image":
            _append(text, content, styles)
        elif kind == "html_inline":
            continue
        elif content:
            _append(text, content, styles)

    return text
