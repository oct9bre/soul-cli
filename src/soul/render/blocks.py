"""Turn document blocks into wrapped, styled terminal lines."""

from __future__ import annotations

from rich.cells import cell_len
from rich.console import Console
from rich.text import Text

from soul.document import Block

_BULLET = "• "


def _styled(text: Text, style: str) -> Text:
    styled = text.copy()
    styled.style = style
    return styled


def _centre(lines: list[Text], width: int) -> list[Text]:
    """Centre each line in `width` cells without changing its text."""
    centred: list[Text] = []
    for line in lines:
        pad = max(0, (width - cell_len(line.plain)) // 2)
        if not pad:
            centred.append(line)
            continue
        shifted = Text(" " * pad)
        shifted.append_text(line)
        centred.append(shifted)
    return centred


def _speech(text: Text, speaker: str) -> Text:
    """Give a speaker's name its own timbre, keeping the rest of the line."""
    spoken = text.copy()
    spoken.stylize("soul.speaker", 0, len(speaker) + 1)
    return spoken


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
    story: bool = False,
) -> list[Text]:
    """Return the lines for one block, including trailing spacing."""
    lines: list[Text] = []

    if block.kind == "empty":
        return lines

    if block.kind == "title":
        lines.extend(
            _centre(_wrap(_styled(block.text, "soul.title"), console, width), width)
        )
        _end(lines, last)

    elif block.kind == "author":
        lines.extend(
            _centre(_wrap(_styled(block.text, "soul.author"), console, width), width)
        )
        _end(lines, last)

    elif block.kind == "heading":
        if story and block.level <= 2:
            style = "soul.heading" if block.level == 1 else "soul.scene"
            lines.extend(
                _centre(_wrap(_styled(block.text, style), console, width), width)
            )
        else:
            if not first:
                lines.append(Text(""))
            lines.extend(_wrap(_styled(block.text, "soul.heading"), console, width))
        _end(lines, last)

    elif block.kind == "paragraph":
        text = (
            _speech(block.text, block.speaker)
            if story and block.speaker
            else block.text
        )
        lines.extend(_wrap(_styled(text, "soul.body"), console, width))
        _end(lines, last)

    elif block.kind == "quote":
        text = (
            _speech(block.text, block.speaker)
            if story and block.speaker
            else block.text
        )
        body = _wrap(_styled(text, "soul.quote"), console, width - 2)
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
        if story:
            lines.extend(_centre([Text("· · ·", style="soul.rule")], width))
        else:
            lines.append(Text("─" * min(max(width, 10), 48), style="soul.rule"))
        _end(lines, last)

    return lines
