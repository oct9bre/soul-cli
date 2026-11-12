from __future__ import annotations

import pytest

from tests.support import render


def test_instant_output_matches_static_and_never_sleeps():
    output, clock, _ = render("::: fade\nhello\n:::", instant=True)

    assert clock.sleeps == []
    assert output.frames == []
    assert "hello" in output.lines


def test_fade_animates_then_settles_on_the_same_lines():
    static, _, _ = render("::: fade duration=0.3\nhello\n:::", instant=True)
    animated, clock, _ = render("::: fade duration=0.3\nhello\n:::", instant=False)

    assert animated.lines == static.lines
    assert len(animated.frames) > 3
    assert animated.frames[-1] == "hello"
    assert clock.sleeps


def test_fade_speed_scales_total_time():
    output, clock, _ = render(
        "::: fade duration=1.0\nhello\n:::",
        instant=False,
        speed=2.0,
    )
    assert output.lines
    assert sum(clock.sleeps) == pytest.approx(0.5, abs=1e-6)


def test_typewriter_reveals_one_character_per_frame():
    output, clock, _ = render("::: type cps=100\nab\n:::", instant=False)

    assert output.frames == ["a", "ab"]
    assert clock.sleeps == pytest.approx([0.01, 0.01])


def test_typewriter_lingers_on_sentence_endings():
    output, clock, _ = render("::: type cps=100\nab.\n:::", instant=False)

    assert clock.sleeps == pytest.approx([0.01, 0.01, 0.03])


def test_pause_directive_waits():
    _, clock, _ = render("::: pause 1.5\n:::", instant=False)
    assert clock.sleeps == [1.5]


def test_pause_is_skipped_when_instant():
    _, clock, _ = render("::: pause 1.5\n:::", instant=True)
    assert clock.sleeps == []


def test_multiple_content_directives_warn_and_use_the_last():
    from rich.text import Text

    from soul.document import Block, Directive, Document
    from soul.runtime import play
    from tests.support import FakeClock, RecordingOutput, make_context

    # The parser forbids nesting, so build the block directly to exercise the
    # runtime's defensive rule.
    document = Document(
        blocks=(
            Block(
                kind="paragraph",
                text=Text("hello"),
                directives=(Directive("fade"), Directive("type")),
            ),
        )
    )
    warnings: list[str] = []
    output = RecordingOutput(instant=True)
    context = make_context(output, FakeClock(), instant=True, warnings=warnings)
    play(document, context)

    assert any("multiple content directives" in warning for warning in warnings)
    assert "hello" in output.lines


def test_non_truecolor_still_settles_cleanly():
    static, _, _ = render("::: fade\nhello\n:::", instant=True)
    animated, _, _ = render(
        "::: fade\nhello\n:::", instant=False, truecolor=False
    )
    assert animated.lines == static.lines


def test_mono_theme_fades_without_colour():
    from soul.theme import MONO

    output, clock, _ = render(
        "::: fade duration=0.2\nhello\n:::",
        instant=False,
        theme=MONO,
        color=False,
    )
    assert "hello" in output.lines
    assert clock.sleeps
