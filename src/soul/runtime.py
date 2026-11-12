"""Walk a document and play its blocks."""

from __future__ import annotations

from soul.document import Block, Document
from soul.effects.base import RenderContext
from soul.effects.pause import PauseEffect
from soul.effects.registry import resolve
from soul.render.blocks import layout


def _play_block(
    block: Block,
    ctx: RenderContext,
    *,
    first: bool,
    last: bool,
) -> None:
    lines = layout(
        block,
        ctx.output.console,
        ctx.output.width,
        first=first,
        last=last,
    )

    pauses = [d for d in block.directives if d.name == "pause"]
    content = [d for d in block.directives if d.name != "pause"]

    for directive in pauses:
        PauseEffect().play([], ctx, directive)

    if not content:
        ctx.print_static(lines)
        return

    if len(content) > 1:
        ctx.warn(
            "multiple content directives on one block; "
            f"using the last one ('::: {content[-1].name}')"
        )

    directive = content[-1]
    effect_type = resolve(directive.name)
    if effect_type is None:
        ctx.warn(f"unknown directive '::: {directive.name}'; rendering it as text")
        ctx.print_static(lines)
        return

    effect_type().play(lines, ctx, directive)


_ALWAYS_ANIMATING = frozenset({"type", "pause"})
_COLOUR_ANIMATING = frozenset({"fade", "pulse", "reveal", "sweep"})


def _will_animate(document: Document, ctx: RenderContext) -> bool:
    if ctx.instant:
        return False
    colour = ctx.capabilities.color and ctx.theme.color
    return any(
        directive.name in _ALWAYS_ANIMATING
        or (colour and directive.name in _COLOUR_ANIMATING)
        for block in document.blocks
        for directive in block.directives
    )


def play(document: Document, ctx: RenderContext) -> None:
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
            )
    finally:
        if hiding_cursor:
            ctx.output.show_cursor()
