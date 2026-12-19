"""Effect lookup by directive name."""

from __future__ import annotations

from soul.effects.assemble import AssembleEffect
from soul.effects.base import Effect
from soul.effects.blink import BlinkEffect
from soul.effects.echo import EchoEffect
from soul.effects.erode import ErodeEffect
from soul.effects.fade import FadeEffect
from soul.effects.falter import FalterEffect
from soul.effects.flash import FlashEffect
from soul.effects.glitch import GlitchEffect
from soul.effects.pause import PauseEffect
from soul.effects.pulse import PulseEffect
from soul.effects.reveal import RevealEffect
from soul.effects.strike import StrikeEffect
from soul.effects.sweep import SweepEffect
from soul.effects.typewriter import TypeWriterEffect
from soul.effects.untype import UntypeEffect
from soul.plugins import plugin_for

_EFFECTS: dict[str, type[Effect]] = {
    FadeEffect.name: FadeEffect,
    TypeWriterEffect.name: TypeWriterEffect,
    PauseEffect.name: PauseEffect,
    PulseEffect.name: PulseEffect,
    RevealEffect.name: RevealEffect,
    SweepEffect.name: SweepEffect,
    GlitchEffect.name: GlitchEffect,
    ErodeEffect.name: ErodeEffect,
    EchoEffect.name: EchoEffect,
    BlinkEffect.name: BlinkEffect,
    UntypeEffect.name: UntypeEffect,
    StrikeEffect.name: StrikeEffect,
    AssembleEffect.name: AssembleEffect,
    FlashEffect.name: FlashEffect,
    FalterEffect.name: FalterEffect,
}


def resolve(name: str) -> type[Effect] | None:
    key = name.lower()
    builtin = _EFFECTS.get(key)
    if builtin is not None:
        return builtin
    plugin = plugin_for(key)
    return plugin.effect if plugin is not None else None
