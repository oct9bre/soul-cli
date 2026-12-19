from __future__ import annotations

from io import StringIO

import pytest
from rich.console import Console
from typer.testing import CliRunner

import soul.cli as cli
from soul.parse import parse_markdown
from soul.render.blocks import layout
from soul.theme import DARK
from tests.support import render


def _layout_lines(source: str, width: int = 40):
    document = parse_markdown(source)
    console = Console(theme=DARK.rich_theme(), width=width, file=StringIO())
    lines = []
    for index, block in enumerate(document.blocks):
        lines.extend(
            layout(
                block,
                console,
                width,
                first=index == 0,
                last=index == len(document.blocks) - 1,
                story=document.stage.story,
            )
        )
    return lines


def test_stage_header_is_parsed_and_builds_the_title_card():
    document = parse_markdown(
        "---\n"
        "story: true\n"
        "title: The Room That Keeps Its Shape\n"
        "author: Omar\n"
        "theme: light\n"
        "tempo: 0.8\n"
        "---\n"
        "\n"
        "# The Lamp\n"
    )

    assert document.stage.story is True
    assert document.stage.title == "The Room That Keeps Its Shape"
    assert document.stage.author == "Omar"
    assert document.stage.theme == "light"
    assert document.stage.tempo == 0.8
    assert [block.kind for block in document.blocks] == [
        "title",
        "author",
        "heading",
    ]


def test_front_matter_without_story_stays_plain_but_keeps_defaults():
    document = parse_markdown(
        "---\ntitle: Notes\ntheme: dark\ntempo: 1.5\n---\n\n# Hi\n"
    )

    assert document.stage.story is False
    assert [block.kind for block in document.blocks] == ["heading"]
    assert document.stage.theme == "dark"
    assert document.stage.tempo == 1.5


def test_bad_stage_values_warn_and_fall_back():
    document = parse_markdown(
        "---\nstory: maybe\ntheme: neon\ntempo: 0\n---\n\nhello\n"
    )

    assert document.stage.story is False
    assert document.stage.theme is None
    assert document.stage.tempo is None
    assert len(document.warnings) == 3
    assert any("'story' must be true or false" in w for w in document.warnings)
    assert any("unknown theme 'neon'" in w for w in document.warnings)
    assert any("tempo must be between" in w for w in document.warnings)


def test_tempo_must_be_a_number():
    document = parse_markdown("---\ntempo: soon\n---\n\nhello\n")
    assert document.stage.tempo is None
    assert any("tempo must be between" in w for w in document.warnings)


def test_speaker_cue_is_recognised_only_in_a_story():
    story = parse_markdown("---\nstory: true\n---\n\n**Mara:** You're late.\n")
    assert story.blocks[0].speaker == "Mara"

    plain = parse_markdown("**Mara:** You're late.\n")
    assert plain.blocks[0].speaker == ""


def test_story_marks_are_centred_while_deeper_headings_stay_left():
    lines = _layout_lines(
        "---\nstory: true\ntitle: Title\n---\n\n"
        "# Chapter\n\n## Scene\n\n### Subhead\n\n---\n\nbody\n"
    )
    plains = [line.plain for line in lines]

    title = next(plain for plain in plains if plain.strip() == "Title")
    chapter = next(plain for plain in plains if plain.strip() == "Chapter")
    scene = next(plain for plain in plains if plain.strip() == "Scene")
    subhead = next(plain for plain in plains if plain.strip() == "Subhead")

    assert title.startswith(" ") and title != "Title"
    assert chapter.startswith(" ") and chapter != "Chapter"
    assert scene.startswith(" ") and scene != "Scene"
    assert subhead == "Subhead"
    assert any(plain.strip() == "· · ·" for plain in plains)


def test_plain_document_does_not_get_stage_marks():
    lines = _layout_lines("# Heading\n\n---\n", width=20)
    plains = [line.plain for line in lines]
    assert "Heading" in plains
    assert not any("· · ·" in plain for plain in plains)
    assert any(set(plain) == {"─"} for plain in plains if plain)


def test_speaker_name_gets_its_own_style():
    document = parse_markdown("---\nstory: true\n---\n\n**Mara:** You're late.\n")
    console = Console(theme=DARK.rich_theme(), width=40, file=StringIO())
    lines = layout(document.blocks[0], console, 40, first=True, last=True, story=True)
    spoken = next(line for line in lines if line.plain.startswith("Mara:"))
    assert any("soul.speaker" in str(span.style) for span in spoken.spans)


def test_story_title_fades_in_and_holds_the_room():
    source = "---\nstory: true\ntitle: T\n---\n\nhello\n"
    output, clock, _ = render(source, instant=False, width=40)

    stage = 1.4 + 1.0
    typed = len("hello") / 28
    assert clock.sleeps[0] == pytest.approx(1 / 30, abs=1e-6)
    assert sum(clock.sleeps) == pytest.approx(stage + typed, abs=1e-6)
    assert output.cursor_events == ["hide", "show"]
    assert output.lines[0].strip() == "T"
    assert "hello" in output.frames


def test_story_marks_are_silent_when_instant():
    source = "---\nstory: true\ntitle: T\n---\n\nhello\n"
    _, clock, _ = render(source, instant=True, width=40)
    assert clock.sleeps == []


def test_story_fade_stays_still_without_colour_but_still_holds():
    source = "---\nstory: true\ntitle: T\n---\n\nhello\n"
    output, clock, _ = render(source, instant=False, width=40, color=False)
    assert clock.sleeps == pytest.approx([1.0] + [1 / 28] * len("hello"))
    assert output.lines[0].strip() == "T"


def test_chapter_and_scene_cards_have_their_own_timing():
    _, chapter_clock, _ = render(
        "---\nstory: true\n---\n\n# One\n", instant=False
    )
    _, scene_clock, _ = render(
        "---\nstory: true\n---\n\n## Two\n", instant=False
    )

    assert sum(chapter_clock.sleeps) == pytest.approx(1.0 + 0.6, abs=1e-6)
    assert sum(scene_clock.sleeps) == pytest.approx(0.6 + 0.3, abs=1e-6)


def test_scene_break_is_held_silence():
    _, clock, _ = render(
        "---\nstory: true\n---\n\nfirst\n\n---\n\nlast\n", instant=False
    )
    typed = [1 / 28] * (len("first") + len("last"))
    assert clock.sleeps == pytest.approx(typed[:5] + [0.7, 0.7] + typed[5:])


def test_spoken_line_takes_a_breath_only_in_a_story():
    _, story_clock, _ = render(
        "---\nstory: true\n---\n\n**Mara:** hi\n", instant=False
    )
    _, plain_clock, _ = render("**Mara:** hi\n", instant=False)

    assert story_clock.sleeps[0] == pytest.approx(0.15)
    assert story_clock.sleeps[1:] == pytest.approx(plain_clock.sleeps)
    assert len(plain_clock.sleeps) > 0


def test_front_matter_sets_theme_and_speed_defaults(monkeypatch, tmp_path):
    seen = {}

    def spy(document, context):
        seen["theme"] = context.theme.name
        seen["speed"] = context.speed
        seen["story"] = document.stage.story

    monkeypatch.setattr(cli, "play", spy)
    source = tmp_path / "story.md"
    source.write_text(
        "---\nstory: true\ntitle: T\ntheme: light\ntempo: 1.5\n---\n\nhi\n",
        encoding="utf-8",
    )

    result = CliRunner().invoke(cli.app, ["--instant", str(source)])

    assert result.exit_code == 0
    assert seen == {"theme": "light", "speed": 1.5, "story": True}


def test_command_line_overrides_front_matter(monkeypatch, tmp_path):
    seen = {}

    def spy(document, context):
        seen["theme"] = context.theme.name
        seen["speed"] = context.speed

    monkeypatch.setattr(cli, "play", spy)
    source = tmp_path / "story.md"
    source.write_text(
        "---\nstory: true\ntheme: light\ntempo: 1.5\n---\n\nhi\n",
        encoding="utf-8",
    )

    result = CliRunner().invoke(
        cli.app,
        ["--instant", "--theme", "mono", "--speed", "2.0", str(source)],
    )

    assert result.exit_code == 0
    assert seen == {"theme": "mono", "speed": 2.0}


def test_invalid_front_matter_theme_warns_but_reads(tmp_path):
    source = tmp_path / "story.md"
    source.write_text(
        "---\nstory: true\ntheme: neon\n---\n\nhello\n", encoding="utf-8"
    )

    result = CliRunner().invoke(cli.app, ["--instant", str(source)])

    assert result.exit_code == 0
    assert "front matter: unknown theme" in result.stderr
    assert "hello" in result.stdout
