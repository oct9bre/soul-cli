"""Story staging: front-matter direction and the narrative grammar it enables.

A story declares itself in front matter. Once it does, the Markdown structures
it already has gain narrative meaning: `#` becomes a chapter card, `##` a scene
card, `---` a held scene break, and `**Name:** ...` becomes a spoken line.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from soul.theme import THEMES

_TEMPO_MIN = 0.1
_TEMPO_MAX = 20.0
_TRUE = {"true", "yes", "on", "1"}
_FALSE = {"false", "no", "off", "0"}


@dataclass(frozen=True)
class Stage:
    """Front-matter direction for a document.

    `story` turns on the narrative grammar. `title` and `author` become stage
    marks on the page. `theme` and `tempo` set defaults that the command line
    can still override.
    """

    story: bool = False
    title: str | None = None
    author: str | None = None
    theme: str | None = None
    tempo: float | None = None


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_stage(raw: str) -> tuple[Stage, list[str]]:
    """Read the simple `key: value` front matter Soul understands.

    Unknown keys are ignored on purpose: front matter often belongs to other
    tools. Malformed *known* settings become warnings and fall back to their
    defaults instead of stopping the reading.
    """
    values: dict[str, str] = {}
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in stripped:
            continue
        key, _, value = stripped.partition(":")
        key = key.strip().lower()
        value = value.strip()
        if value and value[0] not in "\"'":
            hash_at = value.find(" #")
            if hash_at != -1:
                value = value[:hash_at].rstrip()
        values[key] = _unquote(value)

    warnings: list[str] = []

    story = False
    if "story" in values:
        raw_story = values["story"].lower()
        if raw_story in _TRUE:
            story = True
        elif raw_story in _FALSE:
            story = False
        else:
            warnings.append(
                f"front matter: 'story' must be true or false, "
                f"got {values['story']!r}"
            )

    title = values.get("title") or None
    author = values.get("author") or None

    theme = None
    if "theme" in values:
        if values["theme"] in THEMES:
            theme = values["theme"]
        else:
            warnings.append(
                f"front matter: unknown theme {values['theme']!r}; "
                f"choose from {', '.join(sorted(THEMES))}"
            )

    tempo = None
    if "tempo" in values:
        raw_tempo = values["tempo"]
        try:
            candidate = float(raw_tempo)
        except ValueError:
            candidate = math.nan
        if not math.isfinite(candidate) or not (_TEMPO_MIN <= candidate <= _TEMPO_MAX):
            warnings.append(
                f"front matter: tempo must be between {_TEMPO_MIN} and "
                f"{_TEMPO_MAX}, got {raw_tempo!r}"
            )
        else:
            tempo = candidate

    stage = Stage(
        story=story,
        title=title,
        author=author,
        theme=theme,
        tempo=tempo,
    )
    return stage, warnings
