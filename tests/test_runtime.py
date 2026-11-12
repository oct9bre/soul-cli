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


def test_cursor_is_hidden_while_animating_and_restored():
    output, _, _ = render("::: fade duration=0.1\nhello\n:::", instant=False)

    assert output.cursor_events == ["hide", "show"]
    assert output.cursor_visible is True


def test_static_render_never_touches_the_cursor():
    output, _, _ = render("::: fade\nhello\n:::", instant=True)

    assert output.cursor_events == []
    assert output.cursor_visible is True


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
