"""Effect lookup by directive name."""

from __future__ import annotations

from soul.effects.base import Effect
from soul.effects.fade import FadeEffect
from soul.effects.pause import PauseEffect
from soul.effects.typewriter import TypeWriterEffect

_EFFECTS: dict[str, type[Effect]] = {
    FadeEffect.name: FadeEffect,
    TypeWriterEffect.name: TypeWriterEffect,
    PauseEffect.name: PauseEffect,
}


def resolve(name: str) -> type[Effect] | None:
    return _EFFECTS.get(name.lower())
