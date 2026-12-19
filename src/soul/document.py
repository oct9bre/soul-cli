"""The document model produced by the parser and consumed by the renderer."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

from rich.text import Text

from soul.story import Stage

BlockKind = Literal[
    "heading", "paragraph", "list", "quote", "code", "rule", "empty", "title", "author"
]


@dataclass(frozen=True)
class Directive:
    """A parsed `::: name` fence attached to the blocks it contains."""

    name: str
    args: tuple[str, ...] = ()
    options: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Block:
    """One renderable unit of the document."""

    kind: BlockKind
    text: Text = field(default_factory=Text)
    directives: tuple[Directive, ...] = ()
    level: int = 0
    ordered: bool = False
    items: tuple[Block, ...] = ()
    lang: str = ""
    speaker: str = ""


@dataclass(frozen=True)
class Document:
    """A parsed Markdown document plus non-fatal parser warnings."""

    blocks: tuple[Block, ...] = ()
    meta: dict[str, Any] = field(default_factory=dict)
    warnings: tuple[str, ...] = ()
    stage: Stage = field(default_factory=Stage)
