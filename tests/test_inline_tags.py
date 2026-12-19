"""Tests for block-level inline effect tags like `[fade:duration=1.4]...[/fade]`."""

from __future__ import annotations

from pathlib import Path

import pytest

from soul.parse import parse_markdown
from soul.parse.directives import parse_inline_tag

INLINE_EXAMPLES = sorted(Path(__file__).resolve().parents[1].joinpath("examples", "showcase-inline").glob("*.md"))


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


def test_line_start_tag_expands_to_a_block_directive() -> None:
    document = parse_markdown("[fade:duration=1.2]Some things take longer.[/fade]\n")

    assert document.warnings == ()
    (block,) = document.blocks
    assert block.kind == "paragraph"
    assert block.text.plain == "Some things take longer."
    assert block.directives[0].name == "fade"
    assert block.directives[0].options == {"duration": "1.2"}


def test_tag_can_wrap_a_blockquote_and_a_list() -> None:
    quote = parse_markdown("[fade:from=cyan]> quoted line\n> second line[/fade]\n")
    (quote_block,) = quote.blocks
    assert quote_block.kind == "quote"
    assert quote_block.directives[0].name == "fade"
    assert quote_block.text.plain == "quoted line second line"

    listing = parse_markdown("[glitch:intensity=0.5]- one\n- two[/glitch]\n")
    (list_block,) = listing.blocks
    assert list_block.kind == "list"
    assert list_block.directives[0].name == "glitch"
    assert [item.text.plain for item in list_block.items] == ["one", "two"]


def test_unclosed_tag_is_closed_at_end_of_document() -> None:
    document = parse_markdown("[fade]No closing tag follows.\n")

    assert document.warnings == ()
    (block,) = document.blocks
    assert block.directives[0].name == "fade"
    assert block.text.plain == "No closing tag follows."


def test_tag_inside_a_code_fence_is_left_as_code() -> None:
    source = "```markdown\n[fade]literal[/fade]\n```\n"
    document = parse_markdown(source)

    assert document.blocks[0].kind == "code"
    assert document.blocks[0].text.plain == "[fade]literal[/fade]"


def test_tag_options_are_validated_like_container_blocks() -> None:
    document = parse_markdown("[fade:glow=yes;duration=0.4]Words.[/fade]\n")

    assert len(document.warnings) == 1
    assert "unknown option 'glow'" in document.warnings[0]


def test_tag_embedded_in_a_paragraph_leaves_only_its_text() -> None:
    document = parse_markdown("Before [fade:duration=1]inside[/fade] after.\n")

    assert document.blocks[0].text.plain == "Before inside after."


@pytest.mark.parametrize(
    "path",
    [path for path in INLINE_EXAMPLES if path.name != "README.md"],
    ids=lambda path: path.name,
)
def test_showcase_inline_examples_parse_and_render_without_leaking_tags(path: Path) -> None:
    from tests.support import render

    source = path.read_text(encoding="utf-8")
    document = parse_markdown(source)
    if path.name == "07-edge-cases.md":
        assert len(document.warnings) == 2
    else:
        assert document.warnings == ()

    output, _, _ = render(source, instant=True, width=80)
    rendered = "\n".join(output.lines)
    assert any(line.strip() for line in output.lines)
    assert not any(
        name in rendered
        for name in ("[fade", "[/fade]", "[type", "[/type]", "[pulse", "[/pulse]", "[reveal", "[sweep")
    )
