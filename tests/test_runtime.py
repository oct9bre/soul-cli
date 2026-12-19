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


def test_plain_paragraph_types_itself_in_by_default():
    output, clock, _ = render("hello\n", instant=False)

    assert output.frames == ["h", "he", "hel", "hell", "hello"]
    assert output.lines == ["hello"]
    assert clock.sleeps == pytest.approx([1 / 28] * 5)
    assert output.cursor_events == ["hide", "show"]


def test_default_typewriter_uses_the_same_punctuation_pauses_as_type():
    output, clock, _ = render("ab.\n", instant=False)

    assert output.frames == ["a", "ab", "ab."]
    assert clock.sleeps == pytest.approx([1 / 28, 1 / 28, 3 / 28])


def test_plain_paragraph_stays_static_when_instant():
    output, clock, _ = render("hello\n", instant=True)

    assert output.frames == []
    assert clock.sleeps == []
    assert output.lines == ["hello"]


def test_plain_paragraph_types_without_colour():
    from soul.theme import MONO

    output, clock, _ = render(
        "hello\n", instant=False, theme=MONO, color=False
    )

    assert output.frames == ["h", "he", "hel", "hell", "hello"]
    assert clock.sleeps == pytest.approx([1 / 28] * 5)
    assert output.cursor_events == ["hide", "show"]


def test_explicit_directive_overrides_default_typewriter():
    output, _, _ = render(
        "::: reveal duration=0.2\nhello\n:::", instant=False
    )

    assert output.frames[0] == "░░░░░"
    assert "h" not in output.frames


@pytest.mark.parametrize(
    ("source", "first"),
    [
        ("# Head\n", "H"),
        ("- one\n", "•"),
        ("> quote\n", "│"),
        ("```\ncode\n```\n", " "),
    ],
)
def test_other_text_blocks_also_type_by_default(source, first):
    output, clock, _ = render(source, instant=False)

    assert output.frames
    assert output.frames[0] == first
    assert clock.sleeps
    assert any(line.strip() for line in output.lines)


def test_unknown_directive_falls_back_to_typewriter():
    output, clock, document = render(
        "::: sparkle\nhello\n:::", instant=False
    )

    assert any("sparkle" in warning for warning in document.warnings)
    assert output.frames[0] == ":"
    assert "hello" in output.frames[-1]
    assert clock.sleeps


def test_typewriter_reveals_one_character_per_frame():
    output, clock, _ = render("::: type cps=100\nab\n:::", instant=False)

    assert output.frames == ["a", "ab"]
    assert clock.sleeps == pytest.approx([0.01, 0.01])


def test_typewriter_appends_and_never_redraws():
    from soul.parse import parse_markdown
    from soul.runtime import play
    from tests.support import FakeClock, RecordingOutput, make_context

    class TrackingOutput(RecordingOutput):
        def __init__(self) -> None:
            super().__init__(instant=False)
            self.pieces: list[str] = []
            self.rewrites = 0

        def write_text(self, text) -> None:  # type: ignore[no-untyped-def]
            self.pieces.append(text.plain)
            super().write_text(text)

        def rewrite_line(self, text, *, erase=True) -> None:  # type: ignore[no-untyped-def]
            self.rewrites += 1
            super().rewrite_line(text, erase=erase)

    output = TrackingOutput()
    context = make_context(output, FakeClock(), instant=False)
    play(parse_markdown("::: type cps=100\nab\n:::"), context)

    assert output.pieces == ["a", "b"]
    assert output.rewrites == 0
    assert output.lines == ["ab"]


def test_typewriter_keeps_inline_styles_per_character():
    from soul.parse import parse_markdown
    from soul.runtime import play
    from tests.support import FakeClock, RecordingOutput, make_context

    class StyleOutput(RecordingOutput):
        def __init__(self) -> None:
            super().__init__(instant=False)
            self.pieces: list[object] = []

        def write_text(self, text) -> None:  # type: ignore[no-untyped-def]
            self.pieces.append(text)
            super().write_text(text)

    output = StyleOutput()
    context = make_context(output, FakeClock(), instant=False)
    play(parse_markdown("::: type cps=100\n**hi**\n:::"), context)

    first = output.pieces[0]
    assert first.plain == "h"
    assert any("soul.strong" in str(span.style) for span in first.spans)


def test_typewriter_lingers_on_sentence_endings():
    output, clock, _ = render("::: type cps=100\nab.\n:::", instant=False)

    assert clock.sleeps == pytest.approx([0.01, 0.01, 0.03])


def test_pacing_compensates_for_drawing_time_without_drift():
    from tests.support import FakeClock, RecordingOutput, make_context

    clock = FakeClock()
    context = make_context(RecordingOutput(instant=False), clock, instant=False)

    context.pause(1 / 30)
    clock.value += 0.010  # time spent drawing the next frame
    context.pause(1 / 30)
    clock.value += 0.010
    context.pause(1 / 30)

    assert clock.sleeps == pytest.approx([1 / 30, 1 / 30 - 0.010, 1 / 30 - 0.010])
    assert clock.value == pytest.approx(3 / 30)


def test_pacing_reanchors_after_a_long_gap():
    from tests.support import FakeClock, RecordingOutput, make_context

    clock = FakeClock()
    context = make_context(RecordingOutput(instant=False), clock, instant=False)

    context.pause(0.1)
    clock.value += 0.5  # unrelated static work between two pauses
    context.pause(0.1)

    assert clock.sleeps == pytest.approx([0.1, 0.1])


def test_pacing_skips_a_sleep_when_a_frame_overruns():
    from tests.support import FakeClock, RecordingOutput, make_context

    clock = FakeClock()
    context = make_context(RecordingOutput(instant=False), clock, instant=False)

    context.pause(0.03)
    clock.value += 0.05
    context.pause(0.03)  # already past the next deadline
    context.pause(0.03)  # fresh gap after re-anchoring

    assert clock.sleeps == pytest.approx([0.03, 0.03])
    assert clock.value == pytest.approx(0.11)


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


def test_mono_theme_does_not_blink_the_fade():
    from soul.theme import MONO

    output, clock, _ = render(
        "::: fade duration=0.2\nhello\n:::",
        instant=False,
        theme=MONO,
        color=False,
    )
    assert "hello" in output.lines
    assert output.frames == []
    assert clock.sleeps == []


def test_slow_playback_adds_frames_instead_of_dropping_the_frame_rate():
    fast, _, _ = render(
        "::: fade duration=0.4\nhello\n:::", instant=False, speed=1.0, fps=30
    )
    slow, clock, _ = render(
        "::: fade duration=0.4\nhello\n:::", instant=False, speed=0.2, fps=30
    )

    # 0.4s at 30fps = 12 steps, 2.0s at 30fps = 60 steps (+ the settling frame).
    assert len(fast.frames) == 13
    assert len(slow.frames) == 61
    assert sum(clock.sleeps) == pytest.approx(2.0, abs=1e-6)


def test_fade_frame_gap_matches_the_requested_fps_at_any_speed():
    _, clock, _ = render(
        "::: fade duration=0.4\nhello\n:::", instant=False, speed=0.5, fps=25
    )
    # 0.8s of wall time drawn at 25fps.
    assert len(clock.sleeps) == 20
    assert clock.sleeps == pytest.approx([1 / 25] * 20, abs=1e-9)


def test_fade_to_settles_on_the_requested_colour():
    from rich.color import Color

    output, _, _ = render(
        "::: fade duration=0.2 from=blue to=red\nhello\n:::",
        instant=False,
    )

    first = output.styled_frames[0]
    final = output.styled_frames[-1]
    assert first.style.color is not None
    assert final.style.color is not None
    assert first.style.color.get_truecolor() == Color.parse("blue").get_truecolor()
    assert final.style.color.get_truecolor() == Color.parse("red").get_truecolor()


def test_fade_to_applies_to_instant_output():
    from rich.color import Color

    output, _, _ = render("::: fade to=red\nhello\n:::", instant=True)

    line = output.styled_lines[0]
    assert line.style.color is not None
    assert line.style.color.get_truecolor() == Color.parse("red").get_truecolor()


def test_fade_to_preserves_inline_attributes():
    from rich.color import Color

    output, _, _ = render("::: fade to=red\n**hi** and `code`\n:::", instant=True)

    line = output.styled_lines[0]
    assert line.style.color is not None
    assert line.style.color.get_truecolor() == Color.parse("red").get_truecolor()
    assert any("bold" in str(span.style) for span in line.spans)


def test_pulse_brightens_then_settles():
    output, clock, _ = render(
        "::: pulse duration=0.4 beats=1 colour=red\nhello\n:::",
        instant=False,
    )

    assert output.frames[0] == "hello"
    assert output.frames[-1] == "hello"
    assert output.lines == ["hello"]
    assert sum(clock.sleeps) == pytest.approx(0.4, abs=1e-6)

    middle = output.styled_frames[len(output.styled_frames) // 2]
    assert middle.spans
    colour = middle.spans[0].style.color
    assert colour is not None
    # The body is a light grey; a pulse toward red drops the blue channel.
    assert colour.get_truecolor().blue < 100


def test_reveal_masks_text_then_locks_it_in():
    output, clock, _ = render(
        "::: reveal duration=0.2\nhello world\n:::",
        instant=False,
    )

    assert output.frames[0] == "░░░░░ ░░░░░"
    assert output.frames[-1] == "hello world"
    assert output.lines == ["hello world"]
    assert sum(clock.sleeps) == pytest.approx(0.2, abs=1e-6)


def test_reveal_accepts_a_custom_mask():
    output, _, _ = render(
        "::: reveal duration=0.2 mask=*\nhello world\n:::",
        instant=False,
    )

    assert output.frames[0] == "***** *****"


def test_reveal_keeps_wide_characters_in_place():
    from rich.cells import cell_len

    output, _, _ = render(
        "::: reveal duration=0.2\nab 中 cd\n:::",
        instant=False,
    )

    assert "中" in output.frames[0]
    assert cell_len(output.frames[0]) == cell_len(output.frames[-1])


def test_sweep_moves_a_highlight_across_the_line():
    output, clock, _ = render(
        "::: sweep duration=0.4 colour=red\nhello world\n:::",
        instant=False,
    )

    assert output.frames[-1] == "hello world"
    assert output.lines == ["hello world"]
    assert sum(clock.sleeps) == pytest.approx(0.4, abs=1e-6)

    varying = [frame for frame in output.styled_frames if len(frame.spans) > 1]
    assert varying
    positions = {(frame.spans[0].start, frame.spans[0].end) for frame in varying}
    assert len(positions) > 1


def test_pulse_frame_gap_matches_the_requested_fps_at_any_speed():
    _, clock, _ = render(
        "::: pulse duration=0.4\nhello\n:::", instant=False, speed=0.5, fps=25
    )

    assert len(clock.sleeps) == 20
    assert clock.sleeps == pytest.approx([1 / 25] * 20, abs=1e-9)


@pytest.mark.parametrize("name", ["pulse", "reveal", "sweep"])
def test_new_effects_are_static_when_instant(name):
    output, clock, _ = render(f"::: {name}\nhello\n:::", instant=True)

    assert output.frames == []
    assert clock.sleeps == []
    assert "hello" in output.lines


@pytest.mark.parametrize("name", ["pulse", "reveal", "sweep"])
def test_new_effects_are_static_in_mono(name):
    from soul.theme import MONO

    output, clock, _ = render(
        f"::: {name}\nhello\n:::",
        instant=False,
        theme=MONO,
        color=False,
    )

    assert output.frames == []
    assert clock.sleeps == []
    assert "hello" in output.lines


@pytest.mark.parametrize(
    "source",
    [
        "::: fade duration=0.2\nhello\n:::",
        "::: pulse duration=0.2\nhello\n:::",
        "::: reveal duration=0.2\nhello\n:::",
        "::: sweep duration=0.2\nhello\n:::",
    ],
)
def test_in_place_effects_never_erase_the_line(source):
    output, _, _ = render(source, instant=False)

    assert output.erasures
    assert all(flag is False for flag in output.erasures)


def test_cursor_is_hidden_while_animating_and_restored():
    output, _, _ = render("::: fade duration=0.1\nhello\n:::", instant=False)

    assert output.cursor_events == ["hide", "show"]
    assert output.cursor_visible is True


def test_static_render_never_touches_the_cursor():
    output, _, _ = render("::: fade\nhello\n:::", instant=True)

    assert output.cursor_events == []
    assert output.cursor_visible is True


@pytest.mark.parametrize("name", ["fade", "pulse", "reveal", "sweep"])
def test_mono_colour_effects_do_not_touch_the_cursor(name):
    from soul.theme import MONO

    output, _, _ = render(
        f"::: {name}\nhello\n:::",
        instant=False,
        theme=MONO,
        color=False,
    )

    assert output.cursor_events == []


def test_type_still_hides_the_cursor_in_mono():
    from soul.theme import MONO

    output, _, _ = render(
        "::: type\nhello\n:::",
        instant=False,
        theme=MONO,
        color=False,
    )

    assert output.cursor_events == ["hide", "show"]


def test_cursor_is_restored_when_playback_is_interrupted():
    from rich.text import Text

    from soul.document import Block, Directive, Document
    from soul.runtime import play
    from tests.support import FakeClock, RecordingOutput, make_context

    class InterruptingOutput(RecordingOutput):
        def rewrite_line(self, text, *, erase=True):  # type: ignore[no-untyped-def]
            raise KeyboardInterrupt

    document = Document(
        blocks=(
            Block(
                kind="paragraph",
                text=Text("hello"),
                directives=(Directive("fade"),),
            ),
        )
    )
    output = InterruptingOutput(instant=False)
    context = make_context(output, FakeClock(), instant=False)

    with pytest.raises(KeyboardInterrupt):
        play(document, context)

    assert output.cursor_events == ["hide", "show"]
    assert output.cursor_visible is True
