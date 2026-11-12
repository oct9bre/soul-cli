"""Turn document blocks into wrapped, styled terminal lines."""

from __future__ import annotations

from rich.console import Console
from rich.text import Text

from soul.document import Block

_BULLET = "• "


def _styled(text: Text, style: str) -> Text:
    styled = text.copy()
    styled.style = style
    return styled


def _wrap(text: Text, console: Console, width: int) -> list[Text]:
    lines = text.wrap(console, max(10, width), overflow="fold")
    for line in lines:
        line.rstrip()
    return list(lines) or [Text("")]


def _prefix(prefix: str, line: Text, style: str) -> Text:
    prefixed = Text(prefix, style=style)
    prefixed.append_text(line)
    return prefixed


def _end(lines: list[Text], last: bool) -> None:
    """Separate blocks with one blank line, except at the end of the document."""
    if not last:
        lines.append(Text(""))


def layout(
    block: Block,
    console: Console,
    width: int,
    *,
    first: bool = False,
    last: bool = False,
) -> list[Text]:
    """Return the lines for one block, including trailing spacing."""
    lines: list[Text] = []

    if block.kind == "empty":
        return lines

    if block.kind == "heading":
        if not first:
            lines.append(Text(""))
        lines.extend(_wrap(_styled(block.text, "soul.heading"), console, width))
        _end(lines, last)

    elif block.kind == "paragraph":
        lines.extend(_wrap(_styled(block.text, "soul.body"), console, width))
        _end(lines, last)

    elif block.kind == "quote":
        body = _wrap(_styled(block.text, "soul.quote"), console, width - 2)
        lines.extend(_prefix("│ ", line, "soul.rule") for line in body)
        _end(lines, last)

    elif block.kind == "list":
        for position, item in enumerate(block.items, start=1):
            marker = f"{position}. " if block.ordered else _BULLET
            body = _wrap(_styled(item.text, "soul.body"), console, width - len(marker))
            indent = " " * len(marker)
            for line_number, line in enumerate(body):
                lines.append(
                    _prefix(marker if line_number == 0 else indent, line, "soul.bullet")
                )
        _end(lines, last)

    elif block.kind == "code":
        source = block.text.plain.splitlines() or [""]
        for raw in source:
            line = Text("  ")
            line.append(raw, style="soul.code_block")
            lines.append(line)
        _end(lines, last)

    elif block.kind == "rule":
        lines.append(Text("─" * min(max(width, 10), 48), style="soul.rule"))
        _end(lines, last)

    return lines
