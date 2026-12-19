from __future__ import annotations

import pytest
from rich.cells import cell_len

from soul.parse import MarkupError, parse_markdown
from soul.parse.directives import parse_directive, validate_directive
from tests.support import render

NEW_EFFECTS = (
    "erode",
    "echo",
    "blink",
    "untype",
    "strike",
    "assemble",
    "flash",
    "falter",
)
CONTENT_EFFECTS = tuple(name for name in NEW_EFFECTS if name != "blink")


def _struck_mask(text) -> list[bool]:  # type: ignore[no-untyped-def]
    mask = [False] * len(text.plain)
    for span in text.spans:
        if getattr(span.style, "strike", False):
            for index in range(span.start, span.end):
                mask[index] = True
    return mask


def _has_reverse(text) -> bool:  # type: ignore[no-untyped-def]
    return any(getattr(span.style, "reverse", False) for span in text.spans)


@pytest.mark.parametrize("name", NEW_EFFECTS)
def test_new_directives_accept_their_defaults(name):
    assert validate_directive(parse_directive(name, f" {name}")) == []


@pytest.mark.parametrize(
    ("name", "params", "message"),
    [
        ("glitch", "chars=", "at least one character"),
        ("glitch", "chars=中", "single-cell"),
        ("erode", "grain=", "at least one character"),
        ("erode", "grain=中", "single-cell"),
        ("erode", "duration=0", "greater than"),
        ("echo", "times=13", "at most 12"),
        ("echo", "times=0", "at least"),
        ("echo", "decay=1.5", "between 0 and 1"),
        ("echo", "gap=-1", "at least"),
        ("blink", "mark=", "at least one character"),
        ("blink", "mark=中", "single-cell"),
        ("blink", "interval=0.01", "at least"),
        ("blink", "duration=0", "greater than"),
        ("untype", "leave=中", "single-cell"),
        ("untype", "cps=0", "greater than"),
        ("strike", "duration=0", "greater than"),
        ("strike", "hold=-1", "at least"),
        ("assemble", "grain=中", "single-cell"),
        ("assemble", "seed=-1", "at least"),
        ("flash", "times=13", "at most 12"),
        ("flash", "interval=0", "at least"),
        ("falter", "cps=0", "greater than"),
        ("falter", "hesitation=0.5", "at least"),
        ("falter", "seed=-1", "at least"),
    ],
)
def test_new_directive_bad_options_are_rejected(name, params, message):
    with pytest.raises(MarkupError, match=message):
        validate_directive(parse_directive(name, f" {name} {params}"))


@pytest.mark.parametrize("name", CONTENT_EFFECTS)
def test_new_content_effects_are_static_when_instant(name):
    output, clock, _ = render(f"::: {name}\nhello\n:::", instant=True)

    assert output.frames == []
    assert clock.sleeps == []
    assert output.lines == ["hello"]


def test_blink_is_silent_when_instant():
    output, clock, _ = render(
        "::: blink duration=0.4 interval=0.2\n:::", instant=True
    )

    assert output.frames == []
    assert clock.sleeps == []
    assert output.lines == []


@pytest.mark.parametrize(
    "name", tuple(name for name in CONTENT_EFFECTS if name != "flash")
)
def test_new_structural_effects_without_colour_do_not_crash(name):
    from soul.theme import MONO

    output, clock, _ = render(
        f"::: {name} duration=0.1 hold=0\nhello\n:::",
        instant=False,
        theme=MONO,
        color=False,
    )

    assert output.lines
    assert all(isinstance(line, str) for line in output.lines)
    assert clock.sleeps


def test_glitch_scrambles_then_snaps_back():
    output, clock, _ = render(
        "::: glitch duration=0.4 intensity=0.5 chars=*\nhello\n:::",
        instant=False,
    )

    assert any("*" in frame for frame in output.frames)
    assert output.frames[-1] == "hello"
    assert output.lines == ["hello"]
    assert sum(clock.sleeps) == pytest.approx(0.4, abs=1e-6)


def test_glitch_is_static_without_colour():
    from soul.theme import MONO

    output, clock, _ = render(
        "::: glitch duration=0.4\nhello\n:::",
        instant=False,
        theme=MONO,
        color=False,
    )

    assert output.frames == []
    assert clock.sleeps == []
    assert output.lines == ["hello"]


def test_erode_holds_then_dissolves_without_changing_width():
    output, clock, _ = render(
        "::: erode duration=0.4 hold=0.1 grain=.\nhello world\n:::",
        instant=False,
    )

    assert output.frames[0] == "hello world"
    assert any("." in frame for frame in output.frames)
    assert all(cell_len(frame) == cell_len("hello world") for frame in output.frames)
    assert output.lines[-1] == " " * len("hello world")
    # The hold plus the dissolve.
    assert sum(clock.sleeps) == pytest.approx(0.5, abs=1e-6)


def test_erode_is_deterministic():
    source = "::: erode duration=0.3 grain=.\nhello\n:::"
    first, _, _ = render(source, instant=False)
    second, _, _ = render(source, instant=False)
    assert first.frames == second.frames


def test_echo_returns_fainter_copies():
    output, clock, _ = render(
        "::: echo times=2 gap=0.1 decay=0.5\nhello\n:::",
        instant=False,
    )

    assert output.lines == ["hello", "hello", "hello"]
    assert clock.sleeps == pytest.approx([0.1, 0.1])
    second = output.styled_lines[1].spans[0].style
    third = output.styled_lines[2].spans[0].style
    assert second.dim is True
    assert third.dim is True
    assert second.color is not None and third.color is not None
    assert second.color.get_truecolor() != third.color.get_truecolor()


def test_blink_shows_a_mark_then_clears_it():
    output, clock, _ = render(
        "::: blink duration=0.4 interval=0.2 mark=_\n:::",
        instant=False,
    )

    assert output.frames == ["_", ""]
    assert output.lines == [""]
    assert clock.sleeps == pytest.approx([0.2, 0.2])
    assert output.erasures[-1] is True


def test_blink_uses_a_cursor_by_default():
    output, _, _ = render(
        "::: blink duration=0.2 interval=0.2\n:::", instant=False
    )
    assert output.frames == ["▌", ""]


def test_untype_retracts_to_the_leave_mark():
    output, clock, _ = render(
        "::: untype hold=0.1 cps=100 leave=…\nhello\n:::",
        instant=False,
    )

    assert output.frames == ["hello", "hell…", "hel…", "he…", "h…", "…"]
    assert output.lines == ["…"]
    assert output.erasures == [False, True, True, True, True, True]
    assert sum(clock.sleeps) == pytest.approx(0.15, abs=1e-6)


def test_untype_can_leave_nothing():
    output, _, _ = render(
        "::: untype hold=0 cps=100 leave=\nab\n:::",
        instant=False,
    )
    assert output.frames[-1] == ""
    assert output.lines == [""]


def test_strike_draws_through_from_left_to_right():
    output, clock, _ = render(
        "::: strike hold=0.1 duration=0.4\nhello\n:::",
        instant=False,
    )

    masks = [_struck_mask(frame) for frame in output.styled_frames]
    counts = [sum(mask) for mask in masks]
    assert counts == sorted(counts)
    assert counts[0] == 0
    assert counts[-1] == 5
    assert any(0 < count < 5 for count in counts)
    assert output.lines == ["hello"]
    assert sum(clock.sleeps) == pytest.approx(0.5, abs=1e-6)


def test_assemble_surfaces_in_a_seeded_order():
    source = "::: assemble duration=0.4 seed=7 grain=.\nabcde f\n:::"
    output, clock, _ = render(source, instant=False)
    repeated, _, _ = render(source, instant=False)

    assert output.frames[0] == "..... ."
    assert output.frames[-1] == "abcde f"
    assert output.lines == ["abcde f"]
    assert output.frames == repeated.frames
    assert sum(clock.sleeps) == pytest.approx(0.4, abs=1e-6)


def test_flash_reverses_then_settles():
    output, clock, _ = render(
        "::: flash times=2 interval=0.2\nhello\n:::",
        instant=False,
    )

    assert len(output.styled_frames) == 4
    assert _has_reverse(output.styled_frames[0])
    assert not _has_reverse(output.styled_frames[1])
    assert _has_reverse(output.styled_frames[2])
    assert not _has_reverse(output.styled_frames[-1])
    assert output.lines == ["hello"]
    assert sum(clock.sleeps) == pytest.approx(0.4, abs=1e-6)


def test_flash_is_static_without_colour():
    from soul.theme import MONO

    output, clock, _ = render(
        "::: flash times=2 interval=0.2\nhello\n:::",
        instant=False,
        theme=MONO,
        color=False,
    )

    assert output.frames == []
    assert clock.sleeps == []
    assert output.lines == ["hello"]


def test_falter_hesitates_deterministically():
    source = "::: falter cps=100 hesitation=3 seed=5\na. b\n:::"
    output, clock, _ = render(source, instant=False)
    repeated, repeated_clock, _ = render(source, instant=False)

    assert output.frames == ["a", "a.", "a. ", "a. b"]
    assert clock.sleeps[1] == pytest.approx(0.03)
    assert sum(clock.sleeps) > 4 * 0.01
    assert clock.sleeps == repeated_clock.sleeps
    assert output.frames == repeated.frames


def test_falter_without_hesitation_matches_a_steady_type():
    output, clock, _ = render(
        "::: falter cps=100 hesitation=1 seed=5\na. b\n:::",
        instant=False,
    )
    assert clock.sleeps == pytest.approx([0.01, 0.01, 0.01, 0.01])
    assert output.lines == ["a. b"]


@pytest.mark.parametrize("name", ["erode", "echo", "untype", "strike", "assemble", "falter"])
def test_new_inline_tags_become_directives(name):
    document = parse_markdown(f"[{name}]hello[/{name}]")
    assert document.warnings == ()
    assert any(d.name == name for d in document.blocks[0].directives)
