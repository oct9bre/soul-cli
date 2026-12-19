"""Themes: semantic style names resolved by Rich, plus fade endpoints."""

from __future__ import annotations

from dataclasses import dataclass

from rich.theme import Theme as RichTheme


@dataclass(frozen=True)
class Theme:
    name: str
    body: str
    heading: str
    quote: str
    code_inline: str
    code_block: str
    rule: str
    bullet: str
    fade_from: str
    fade_to: str
    highlight: str
    title: str = ""
    author: str = ""
    scene: str = ""
    speaker: str = ""
    color: bool = True

    def rich_theme(self) -> RichTheme:
        return RichTheme(
            {
                "soul.body": self.body,
                "soul.heading": self.heading,
                "soul.quote": self.quote,
                "soul.code_inline": self.code_inline,
                "soul.code_block": self.code_block,
                "soul.rule": self.rule,
                "soul.bullet": self.bullet,
                "soul.strong": "bold",
                "soul.em": "italic",
                "soul.link": "underline",
                "soul.title": self.title or self.heading,
                "soul.author": self.author or self.quote,
                "soul.scene": self.scene or self.heading,
                "soul.speaker": self.speaker or self.heading,
            }
        )


DARK = Theme(
    name="dark",
    body="grey85",
    heading="bold #5fd7d7",
    quote="italic grey58",
    code_inline="#ffd787",
    code_block="grey74",
    rule="grey35",
    bullet="grey50",
    fade_from="#1c1c1c",
    fade_to="#d7d7d7",
    highlight="#ffffff",
    title="bold #ffffff",
    author="italic grey62",
    scene="bold #87afd7",
    speaker="bold #ffd787",
)

LIGHT = Theme(
    name="light",
    body="#262626",
    heading="bold #005f87",
    quote="italic #585858",
    code_inline="#af5f00",
    code_block="#444444",
    rule="#b2b2b2",
    bullet="#767676",
    fade_from="#e4e4e4",
    fade_to="#262626",
    highlight="#000000",
    title="bold #000000",
    author="italic #585858",
    scene="bold #005f87",
    speaker="bold #af5f00",
)

MONO = Theme(
    name="mono",
    body="",
    heading="bold",
    quote="italic",
    code_inline="underline",
    code_block="",
    rule="",
    bullet="",
    fade_from="#808080",
    fade_to="#ffffff",
    highlight="#ffffff",
    title="bold",
    author="italic",
    scene="bold",
    speaker="bold",
    color=False,
)

THEMES = {theme.name: theme for theme in (DARK, LIGHT, MONO)}


def get_theme(name: str) -> Theme:
    try:
        return THEMES[name]
    except KeyError:
        raise KeyError(name) from None
