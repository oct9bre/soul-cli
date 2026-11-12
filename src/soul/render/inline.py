"""Markdown inline spans to `rich.text.Text`, using semantic style names."""

from __future__ import annotations

from typing import Iterable, Sequence

from rich.text import Text

_STYLE_BY_TOKEN = {
    "em_open": "soul.em",
    "strong_open": "soul.strong",
    "link_open": "soul.link",
}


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
            _append(text, content, styles)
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
