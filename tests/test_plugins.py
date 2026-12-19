from __future__ import annotations

from collections.abc import Callable

import pytest
from rich.text import Text

import soul.plugins as plugins
from soul.document import Directive
from soul.effects.base import RenderContext
from soul.effects.fade import FadeEffect
from soul.effects.registry import resolve
from soul.parse import MarkupError, parse_markdown
from soul.parse.directives import directive_names, validate_directive
from tests.support import render


class RecordingEffect:
    name = "sparkle"
    OPTIONS = ("duration", "colour")
    calls: list[Directive] = []

    @classmethod
    def validate_directive(cls, directive: Directive) -> list[str]:
        duration = directive.options.get("duration")
        if duration is not None and float(duration) <= 0:
            raise MarkupError(
                "directive '::: sparkle': duration must be greater than 0"
            )
        return ["sparkle notes: colour is optional"]

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        RecordingEffect.calls.append(directive)
        ctx.print_static(lines)


class LooseEffect:
    name = "loose"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        assert directive.options["anything"] == "yes"
        ctx.print_static(lines)


class WrongNameEffect:
    name = "something-else"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        return None


class BrokenEffect:
    name = "broken"

    @property
    def play(self) -> Callable[[], None]:
        return lambda: None


class FakeEntryPoint:
    def __init__(self, name: str, target: object) -> None:
        self.name = name
        self.target = target

    def load(self) -> object:
        if isinstance(self.target, Exception):
            raise self.target
        return self.target


@pytest.fixture(autouse=True)
def fresh_plugins():
    plugins.reset_plugins()
    RecordingEffect.calls = []
    yield
    plugins.reset_plugins()


def install(monkeypatch: pytest.MonkeyPatch, *entries: FakeEntryPoint) -> None:
    monkeypatch.setattr(
        "importlib.metadata.entry_points",
        lambda **kwargs: list(entries),
    )
    plugins.reset_plugins()


def test_entry_point_directive_parses_validates_and_plays(monkeypatch):
    install(monkeypatch, FakeEntryPoint("sparkle", RecordingEffect))

    assert "sparkle" in directive_names()
    assert resolve("sparkle") is RecordingEffect

    document = parse_markdown(
        "::: sparkle duration=0.2 colour=red\nhello\n:::\n"
    )
    assert document.warnings == ("sparkle notes: colour is optional",)
    directive = document.blocks[0].directives[0]
    assert directive.name == "sparkle"
    assert directive.options == {"duration": "0.2", "colour": "red"}

    output, _, _ = render(
        "::: sparkle duration=0.2 colour=red\nhello\n:::", instant=False
    )
    assert RecordingEffect.calls
    assert output.lines == ["hello"]


def test_plugin_without_options_keeps_its_own_option_names(monkeypatch):
    install(monkeypatch, FakeEntryPoint("loose", LooseEffect))

    warnings = validate_directive(
        Directive("loose", options={"anything": "yes"})
    )
    assert warnings == []

    document = parse_markdown("::: loose anything=yes\nhello\n:::")
    assert document.warnings == ()


def test_plugin_options_warn_when_declared(monkeypatch):
    install(monkeypatch, FakeEntryPoint("sparkle", RecordingEffect))

    warnings = validate_directive(
        Directive("sparkle", options={"duration": "1", "glow": "yes"})
    )
    assert any("unknown option 'glow'" in warning for warning in warnings)
    assert any("colour, duration" in warning for warning in warnings)


def test_plugin_validation_errors_are_reported(monkeypatch):
    install(monkeypatch, FakeEntryPoint("sparkle", RecordingEffect))

    with pytest.raises(MarkupError, match="duration must be greater than 0"):
        parse_markdown("::: sparkle duration=0\nhello\n:::")


def test_plugin_inline_and_block_tags_are_recognized(monkeypatch):
    install(monkeypatch, FakeEntryPoint("sparkle", RecordingEffect))

    block = parse_markdown(
        "[sparkle:duration=0.2]At the start of a line.[/sparkle]\n"
    )
    assert block.warnings == ("sparkle notes: colour is optional",)
    assert block.blocks[0].directives[0].name == "sparkle"

    inline = parse_markdown(
        "Before [sparkle:duration=0.2]inside[/sparkle] after.\n"
    )
    assert inline.warnings == ()
    paragraph = inline.blocks[0]
    assert paragraph.text.plain == "Before inside after."
    assert any("soul.sparkle" in str(span.style) for span in paragraph.text.spans)


def test_broken_or_mismatched_plugins_are_ignored(monkeypatch):
    install(
        monkeypatch,
        FakeEntryPoint("broken", BrokenEffect),
        FakeEntryPoint("wrong", WrongNameEffect),
        FakeEntryPoint("missing", RuntimeError("no such module")),
        FakeEntryPoint("notaclass", object()),
        FakeEntryPoint("Bad Name", RecordingEffect),
    )

    assert "broken" not in directive_names()
    assert resolve("broken") is None
    failures = plugins.plugin_failures()
    assert "play" in failures["broken"]
    assert "name must be" in failures["wrong"]
    assert "failed to load" in failures["missing"]
    assert "effect class" in failures["notaclass"]
    assert any("invalid directive name" in reason for reason in failures.values())

    document = parse_markdown("::: broken\nhello\n:::")
    assert any("unknown directive '::: broken'" in w for w in document.warnings)


def test_duplicate_entry_points_are_rejected(monkeypatch):
    install(
        monkeypatch,
        FakeEntryPoint("sparkle", RecordingEffect),
        FakeEntryPoint("sparkle", RecordingEffect),
    )

    assert plugins.plugin_for("sparkle") is None
    assert "duplicate" in plugins.plugin_failures()["sparkle"]


def test_builtin_directive_wins_over_a_plugin(monkeypatch):
    class FakeFade:
        name = "fade"

        def play(
            self,
            lines: list[Text],
            ctx: RenderContext,
            directive: Directive,
        ) -> None:
            return None

    install(monkeypatch, FakeEntryPoint("fade", FakeFade))

    assert resolve("fade") is FadeEffect
    assert parse_markdown("::: fade\nhello\n:::").blocks[0].directives[0].name == "fade"


def test_reset_plugins_discovers_new_metadata(monkeypatch):
    install(monkeypatch, FakeEntryPoint("sparkle", RecordingEffect))
    assert plugins.plugin_for("sparkle") is not None

    monkeypatch.setattr(
        "importlib.metadata.entry_points",
        lambda **kwargs: [],
    )
    plugins.reset_plugins()
    assert plugins.plugin_for("sparkle") is None
