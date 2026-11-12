from __future__ import annotations

import pytest

from soul.parse import MarkupError, parse_markdown
from soul.parse.directives import (
    first_arg,
    number_option,
    parse_directive,
    unknown_directive,
    validate_directive,
)


def test_parses_options_and_positional_arguments():
    directive = parse_directive("fade", " fade duration=1.2 from=#332b2b")
    assert directive.name == "fade"
    assert directive.options == {"duration": "1.2", "from": "#332b2b"}

    pause = parse_directive("pause", " pause 2.5")
    assert pause.args == ("2.5",)
    assert first_arg(pause, "duration") == "2.5"


def test_number_defaults_and_bounds():
    directive = parse_directive("fade", " fade")
    assert number_option(directive, "duration", 0.6) == 0.6

    with pytest.raises(MarkupError):
        number_option(parse_directive("fade", " fade nope"), "duration", 0.6)


def test_bad_option_value_is_rejected():
    with pytest.raises(MarkupError, match="must be a number"):
        validate_directive(parse_directive("fade", " fade duration=soon"))

    with pytest.raises(MarkupError, match="greater than"):
        validate_directive(parse_directive("fade", " fade duration=0"))

    with pytest.raises(MarkupError, match="at least"):
        validate_directive(parse_directive("type", " type linger=0.5"))


def test_bad_colour_is_rejected():
    with pytest.raises(MarkupError, match="must be a colour"):
        validate_directive(parse_directive("fade", " fade from=notacolour"))


def test_positional_and_key_together_is_rejected():
    directive = parse_directive("pause", " pause 2 duration=3")
    with pytest.raises(MarkupError, match="not both"):
        validate_directive(directive)


def test_unknown_option_warns_but_does_not_fail():
    warnings = validate_directive(parse_directive("pause", " pause glow=yes 1"))
    assert any("unknown option 'glow'" in warning for warning in warnings)


def test_duplicate_option_is_rejected():
    with pytest.raises(MarkupError, match="given twice"):
        parse_directive("pause", " pause duration=1 duration=2")


def test_unknown_directive_detection():
    assert unknown_directive("::: sparkle") == "sparkle"
    assert unknown_directive("::: fade") is None
    assert unknown_directive(":::") is None
    assert unknown_directive("ordinary prose") is None


def test_unknown_directive_survives_as_text():
    document = parse_markdown("::: sparkle\nhello\n:::")
    assert any("sparkle" in warning for warning in document.warnings)
    assert any("hello" in block.text.plain for block in document.blocks)


def test_nested_directives_are_rejected():
    with pytest.raises(MarkupError, match="nested directive"):
        parse_markdown("::: fade\n::: type\nx\n:::\n:::")


def test_empty_container_keeps_its_directive():
    document = parse_markdown("::: pause 1.5\n:::")
    assert len(document.blocks) == 1
    assert document.blocks[0].kind == "empty"
    assert document.blocks[0].directives[0].name == "pause"


def test_closing_fence_alone_does_not_warn():
    document = parse_markdown("::: fade\nx\n:::")
    assert document.warnings == ()
