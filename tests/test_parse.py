from __future__ import annotations

from soul.parse import parse_markdown


def test_front_matter_is_kept_but_not_rendered():
    document = parse_markdown("---\ntheme: dark\ntitle: A letter\n---\n\n# Hi\n")
    assert "theme: dark" in str(document.meta["raw"])
    assert [block.kind for block in document.blocks] == ["heading"]


def test_unclosed_directive_is_forgiving_at_end_of_document():
    document = parse_markdown("::: fade\nhello\n")
    assert document.blocks[0].directives[0].name == "fade"
    assert document.blocks[0].text.plain == "hello"


def test_empty_fade_block_does_not_crash():
    document = parse_markdown("::: fade\n:::")
    assert document.blocks[0].kind == "empty"


def test_nested_list_items_are_flattened():
    document = parse_markdown("- one\n  - two\n")
    block = document.blocks[0]
    assert block.kind == "list"
    assert len(block.items) == 2
    assert [item.text.plain for item in block.items] == ["one", "two"]


def test_hard_break_is_preserved():
    document = parse_markdown("one  \ntwo")
    assert document.blocks[0].text.plain == "one\ntwo"


def test_code_fence_does_not_emit_directive_warnings():
    document = parse_markdown("```md\n::: sparkle\n```\n")
    assert document.warnings == ()
    assert "::: sparkle" in document.blocks[0].text.plain
