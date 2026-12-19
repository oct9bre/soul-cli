"""Walk a document and play its blocks."""

from __future__ import annotations

from rich.text import Text

from soul.document import Block, Directive, Document
from soul.effects.base import RenderContext
from soul.effects.blink import BlinkEffect
from soul.effects.fade import FadeEffect
from soul.effects.pause import PauseEffect
from soul.effects.registry import resolve
from soul.effects.typewriter import TypeWriterEffect
from soul.parse.directives import KNOWN_DIRECTIVES
from soul.plugins import plugin_for
from soul.render.blocks import layout

# Stage grammar: a story's title fades in and holds the room; chapter and scene
# cards arrive more briefly; a scene break is mostly the silence around it.
_STAGE_FADES: dict[str | int, tuple[str, str]] = {
    "title": ("1.4", "1.0"),
    1: ("1.0", "0.6"),
    2: ("0.6", "0.3"),
}

# Nothing written pops into place. A text block with no content directive
# arrives one character at a time, like the page is being written while you
# watch. Explicit directives (and a story's stage cards) remain the override.
_TYPEWRITER_KINDS = frozenset({"heading", "paragraph", "list", "quote", "code"})
_DEFAULT_TYPE = Directive("type")


def _stage_card(block: Block, lines: list[Text], ctx: RenderContext) -> bool:
    """Play a story's automatic stage card. Returns True when it handled it."""
    key: str | int
    if block.kind == "title":
        key = "title"
    elif block.kind == "heading" and block.level in (1, 2):
        key = block.level
    else:
        return False
    duration, hold = _STAGE_FADES[key]
    FadeEffect().play(
        lines, ctx, Directive("fade", options={"duration": duration})
    )
    ctx.pause(float(hold))
    return True


def _play_block(
    block: Block,
    ctx: RenderContext,
    *,
    first: bool,
    last: bool,
    story: bool = False,
) -> None:
    lines = layout(
        block,
        ctx.output.console,
        ctx.output.width,
        first=first,
        last=last,
        story=story,
    )

    pauses = [d for d in block.directives if d.name in ("pause", "blink")]
    content = [d for d in block.directives if d.name not in ("pause", "blink")]

    for directive in pauses:
        if directive.name == "blink":
            BlinkEffect().play([], ctx, directive)
        else:
            PauseEffect().play([], ctx, directive)

    if content:
        if len(content) > 1:
            ctx.warn(
                "multiple content directives on one block; "
                f"using the last one ('::: {content[-1].name}')"
            )
        directive = content[-1]
        effect_type = resolve(directive.name)
        if effect_type is None:
            ctx.warn(f"unknown directive '::: {directive.name}'; rendering it as text")
            _typewrite(block, lines, ctx)
            return
        effect_type().play(lines, ctx, directive)
        return

    if story:
        if block.speaker:
            # A breath before an utterance, so replies do not land on top of
            # the line they answer.
            ctx.pause(0.15)
        if _stage_card(block, lines, ctx):
            return
        if block.kind == "rule":
            ctx.pause(0.7)
            ctx.print_static(lines)
            ctx.pause(0.7)
            return

    _typewrite(block, lines, ctx)


def _typewrite(block: Block, lines: list[Text], ctx: RenderContext) -> None:
    """Write a block with the default typewriter, or print it if it has no text."""
    if block.kind in _TYPEWRITER_KINDS:
        TypeWriterEffect().play(lines, ctx, _DEFAULT_TYPE)
    else:
        ctx.print_static(lines)


_ALWAYS_ANIMATING = frozenset(
    {
        "type",
        "pause",
        "erode",
        "echo",
        "blink",
        "untype",
        "strike",
        "assemble",
        "falter",
    }
)
_COLOUR_ANIMATING = frozenset(
    {"fade", "pulse", "reveal", "sweep", "glitch", "flash"}
)


def _will_animate(document: Document, ctx: RenderContext) -> bool:
    if ctx.instant:
        return False
    colour = ctx.capabilities.color and ctx.theme.color
    story = document.stage.story
    for block in document.blocks:
        if any(
            directive.name in _ALWAYS_ANIMATING
            or (colour and directive.name in _COLOUR_ANIMATING)
            or (
                directive.name not in KNOWN_DIRECTIVES
                and plugin_for(directive.name) is not None
            )
            for directive in block.directives
        ):
            return True
        content = [
            directive
            for directive in block.directives
            if directive.name not in ("pause", "blink")
        ]
        if content:
            # An effect the registry does not know falls back to the typewriter.
            if resolve(content[-1].name) is None:
                return True
            continue
        if story and (
            block.kind == "title"
            or (block.kind == "heading" and block.level in (1, 2))
        ):
            if colour:
                return True
            continue
        if block.kind in _TYPEWRITER_KINDS:
            return True
    return False


def play(document: Document, ctx: RenderContext) -> None:
    story = document.stage.story
    hiding_cursor = _will_animate(document, ctx)
    if hiding_cursor:
        # A visible cursor blinks at the end of every redrawn line and at the
        # start of the next one. Hide it for the whole performance.
        ctx.output.hide_cursor()
    try:
        last_visible = max(
            (index for index, block in enumerate(document.blocks) if block.kind != "empty"),
            default=-1,
        )
        for index, block in enumerate(document.blocks):
            _play_block(
                block,
                ctx,
                first=index == 0,
                last=index == last_visible,
                story=story,
            )
    finally:
        if hiding_cursor:
            ctx.output.show_cursor()
