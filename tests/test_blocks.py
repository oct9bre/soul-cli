from __future__ import annotations

from io import StringIO

from rich.console import Console

from soul.parse import parse_markdown
from soul.render.blocks import layout
from soul.theme import DARK


def _lines(source: str, width: int = 40):
    document = parse_markdown(source)
    console = Console(theme=DARK.rich_theme(), width=width, file=StringIO())
    result = []
    for index, block in enumerate(document.blocks):
        result.extend(layout(block, console, width, first=index == 0))
    return result


def test_heading_has_no_leading_blank_when_first():
    lines = _lines("# Title")
    assert lines[0].plain == "Title"
    assert lines[-1].plain == ""


def test_second_heading_is_separated():
    lines = _lines("# One\n\n## Two")
    assert lines[0].plain == "One"
    assert "" in [line.plain for line in lines[1:-1]]


def test_paragraph_wraps_to_width():
    lines = _lines("word " * 30, width=20)
    content = [line for line in lines if line.plain]
    assert content
    assert all(len(line.plain) <= 20 for line in content)


def test_unordered_list_uses_bullets():
    lines = _lines("- alpha\n- beta")
    assert lines[0].plain.startswith("• alpha")
    assert lines[1].plain.startswith("• beta")


def test_ordered_list_numbers_items():
    lines = _lines("1. alpha\n2. beta")
    assert lines[0].plain.startswith("1. alpha")
    assert lines[1].plain.startswith("2. beta")


def test_quote_is_prefixed():
    lines = _lines("> a quiet line")
    assert lines[0].plain.startswith("│ ")


def test_code_is_indented_and_unstyled_by_body():
    lines = _lines("```python\nprint('hi')\n```")
    assert lines[0].plain == "  print('hi')"


def test_rule_is_bounded():
    lines = _lines("---")
    assert set(lines[0].plain) == {"─"}
    assert len(lines[0].plain) <= 48


def test_last_block_has_no_trailing_blank_line():
    document = parse_markdown("one\n\ntwo")
    console = Console(theme=DARK.rich_theme(), width=40, file=StringIO())
    lines = []
    for index, block in enumerate(document.blocks):
        lines.extend(
            layout(
                block,
                console,
                40,
                first=index == 0,
                last=index == len(document.blocks) - 1,
            )
        )
    assert lines[-1].plain == "two"
