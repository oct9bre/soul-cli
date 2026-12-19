"""Markdown to Soul document conversion.

The CommonMark parser does the hard work; Soul only maps its tokens onto a small
block model and extracts the directive fences it understands.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from markdown_it import MarkdownIt
from markdown_it.token import Token
from mdit_py_plugins.container import container_plugin
from mdit_py_plugins.front_matter import front_matter_plugin
from rich.text import Text

from soul.document import Block, BlockKind, Directive, Document
from soul.parse.directives import INLINE_TAG_RE as _INLINE_TAG_RE
from soul.parse.directives import (
    MarkupError,
    directive_names,
    is_known_directive,
    parse_directive,
    parse_inline_tag,
    unknown_directive,
    validate_directive,
)
from soul.sanitize import clean_source
from soul.story import Stage, parse_stage

# A spoken line: a paragraph opening with `**Name:** text`.
_SPEAKER_RE = re.compile(r"^\*\*([^*\n]{1,48}?):\*\*\s+\S")
_INLINE_OPEN_RE = re.compile(r"^ {0,3}\[([A-Za-z][\w-]*)(?::([^\]]*))?\](.*)$")


def _is_fence(line: str) -> bool:
    stripped = line.lstrip()
    return stripped.startswith(("```", "~~~"))


def _inline_closing(name: str) -> re.Pattern[str]:
    return re.compile(r"\[/" + re.escape(name) + r"\]", re.IGNORECASE)


def _inline_options(params: str) -> str:
    """Turn `a=1;b=2` into the whitespace options a container fence expects."""
    return " ".join(part.strip() for part in params.split(";") if part.strip())


def expand_inline_tags(source: str) -> str:
    """Convert block-level `[effect:options]...[/effect]` tags to fenced divs.

    Markdown can only wrap block constructs (lists, quotes, code, rules) with
    container fences, so a tag that starts a line is expanded before parsing.
    Tags left inside a paragraph are still handled as inline spans later.
    """
    lines = source.splitlines()
    output: list[str] = []
    in_fence = False
    active: str | None = None
    closing: re.Pattern[str] | None = None

    for line in lines:
        if active is not None:
            if not in_fence and _is_fence(line):
                in_fence = True
                output.append(line)
                continue
            if in_fence:
                output.append(line)
                if _is_fence(line):
                    in_fence = False
                continue
            assert closing is not None
            match = closing.search(line)
            if match is None:
                output.append(line)
                continue
            before = line[: match.start()].rstrip()
            after = line[match.end() :].strip()
            if before:
                output.append(before)
            output.append(":::")
            active = None
            closing = None
            if after:
                output.append(after)
            continue

        if _is_fence(line):
            in_fence = not in_fence
            output.append(line)
            continue
        if in_fence:
            output.append(line)
            continue

        match = _INLINE_OPEN_RE.match(line)
        if match and is_known_directive(match.group(1)):
            name = match.group(1).lower()
            options = _inline_options(match.group(2) or "")
            output.append(f"::: {name}" + (f" {options}" if options else ""))
            rest = match.group(3)
            closing = _inline_closing(name)
            close_match = closing.search(rest)
            if close_match is None:
                if rest.strip():
                    output.append(rest)
                active = name
            else:
                before = rest[: close_match.start()].strip()
                after = rest[close_match.end() :].strip()
                if before:
                    output.append(before)
                output.append(":::")
                closing = None
                if after:
                    output.append(after)
            continue

        output.append(line)

    if active is not None:
        output.append(":::")

    return "\n".join(output)


def _build_parser() -> MarkdownIt:
    md = MarkdownIt("commonmark", {"html": False})
    md.use(front_matter_plugin)
    for name in directive_names():
        md.use(container_plugin, name=name)
    return md


@dataclass
class _ListBuilder:
    ordered: bool
    items: list[Text] = field(default_factory=list)
    current: Text | None = None

    def start_item(self) -> None:
        self.current = Text()

    def add_inline(self, text: Text) -> None:
        if self.current is None:
            self.current = Text()
        if self.current.plain:
            self.current.append(" ")
        self.current.append_text(text)

    def finish_item(self) -> None:
        if self.current is not None:
            if self.current.plain.strip():
                self.items.append(self.current)
            self.current = None

    def absorb(self, other: _ListBuilder) -> None:
        self.items.extend(other.items)


def _block(
    kind: BlockKind,
    text: Text,
    directives: list[Directive],
    *,
    level: int = 0,
    ordered: bool = False,
    items: tuple[Block, ...] = (),
    lang: str = "",
    speaker: str = "",
) -> Block:
    return Block(
        kind=kind,
        text=text,
        directives=tuple(directives),
        level=level,
        ordered=ordered,
        items=items,
        lang=lang,
        speaker=speaker,
    )


def _container_name(token_type: str, suffix: str) -> str:
    return token_type[len("container_") : -len(suffix)]


def _line_of(token: Token) -> int | None:
    token_map = token.map
    if token_map:
        return token_map[0] + 1
    return None


def parse_markdown(source: str) -> Document:
    # Imported lazily: render.inline imports directive helpers from this package,
    # so a module-level import here would close the package import cycle.
    from soul.render.inline import inline_to_text

    tokens = _build_parser().parse(expand_inline_tags(clean_source(source)))
    blocks: list[Block] = []
    warnings: list[str] = []
    active: list[Directive] = []
    container_marks: list[int] = []
    quote_depth = 0
    list_stack: list[_ListBuilder] = []
    meta: dict[str, str] = {}
    stage = Stage()

    index = 0
    while index < len(tokens):
        token = tokens[index]
        kind = token.type

        if kind == "front_matter":
            meta["raw"] = token.content
            stage, stage_warnings = parse_stage(token.content)
            warnings.extend(stage_warnings)
            index += 1
            continue

        if kind.startswith("container_") and kind.endswith("_open"):
            name = _container_name(kind, "_open")
            if active:
                line = _line_of(token)
                where = f" on line {line}" if line else ""
                raise MarkupError(
                    f"nested directive '::: {name}'{where} is not supported; "
                    f"it is inside '::: {active[-1].name}'"
                )
            directive = parse_directive(name, token.info)
            warnings.extend(validate_directive(directive))
            active.append(directive)
            container_marks.append(len(blocks))
            index += 1
            continue

        if kind.startswith("container_") and kind.endswith("_close"):
            name = _container_name(kind, "_close")
            if not active or active[-1].name != name:
                raise MarkupError(f"unbalanced directive fence for '::: {name}'")
            directive = active.pop()
            mark = container_marks.pop()
            if len(blocks) == mark:
                # An empty directive still matters: `::: pause` is pure silence.
                blocks.append(Block(kind="empty", directives=(directive,)))
            index += 1
            continue

        if kind in ("bullet_list_open", "ordered_list_open"):
            list_stack.append(_ListBuilder(ordered=kind.startswith("ordered")))
            index += 1
            continue

        if kind == "list_item_open":
            if list_stack:
                list_stack[-1].start_item()
            index += 1
            continue

        if kind == "list_item_close":
            if list_stack:
                list_stack[-1].finish_item()
            index += 1
            continue

        if kind in ("bullet_list_close", "ordered_list_close"):
            if list_stack:
                builder = list_stack.pop()
                if list_stack:
                    # The parent item is still open; commit it before appending
                    # the nested items so source order is preserved.
                    list_stack[-1].finish_item()
                    list_stack[-1].absorb(builder)
                else:
                    items = tuple(Block(kind="paragraph", text=text) for text in builder.items)
                    blocks.append(
                        _block("list", Text(), active, ordered=builder.ordered, items=items)
                    )
            index += 1
            continue

        if kind == "inline":
            if list_stack:
                list_stack[-1].add_inline(inline_to_text(token.children))
            index += 1
            continue

        if kind == "blockquote_open":
            quote_depth += 1
            index += 1
            continue

        if kind == "blockquote_close":
            quote_depth = max(0, quote_depth - 1)
            index += 1
            continue

        if kind == "heading_open":
            inline = tokens[index + 1] if index + 1 < len(tokens) else None
            text = inline_to_text(inline.children if inline is not None else None)
            if list_stack:
                list_stack[-1].add_inline(text)
            else:
                level = int(token.tag[1]) if token.tag[1:].isdigit() else 1
                blocks.append(_block("heading", text, active, level=level))
            index += 3
            continue

        if kind == "paragraph_open":
            if list_stack:
                index += 1
                continue
            inline = tokens[index + 1] if index + 1 < len(tokens) else None

            # Check for inline tag wrapping the paragraph
            paragraph_directives = list(active)
            raw_content = inline.content if inline is not None else ""
            stripped_content = raw_content.strip()
            match = _INLINE_TAG_RE.match(stripped_content)
            if match and is_known_directive(match.group(1)):
                tag_name = match.group(1).lower()
                params = match.group(2) or ""
                try:
                    dir_obj = parse_inline_tag(tag_name, params)
                    warnings.extend(validate_directive(dir_obj))
                    paragraph_directives.append(dir_obj)
                except Exception:
                    pass

            speaker = ""
            if stage.story:
                speaker_match = _SPEAKER_RE.match(stripped_content)
                if speaker_match:
                    speaker = speaker_match.group(1).strip()

            text = inline_to_text(inline.children if inline is not None else None)
            plain = text.plain.strip()
            if plain:
                unknown_name = unknown_directive(plain)
                if unknown_name is not None:
                    warnings.append(
                        f"unknown directive '::: {unknown_name}'; rendering it as text"
                    )
                blocks.append(
                    _block(
                        "quote" if quote_depth else "paragraph",
                        text,
                        paragraph_directives,
                        speaker=speaker,
                    )
                )
            index += 3
            continue

        if kind == "fence":
            info = (token.info or "").strip()
            lang = info.split()[0] if info else ""
            text = Text((token.content or "").rstrip("\n"))
            if list_stack:
                list_stack[-1].add_inline(text)
            else:
                blocks.append(_block("code", text, active, lang=lang))
            index += 1
            continue

        if kind == "code_block":
            text = Text((token.content or "").rstrip("\n"))
            if list_stack:
                list_stack[-1].add_inline(text)
            else:
                blocks.append(_block("code", text, active))
            index += 1
            continue

        if kind == "hr":
            if not list_stack:
                blocks.append(_block("rule", Text(), active))
            index += 1
            continue

        index += 1

    if stage.story:
        stage_marks: list[Block] = []
        if stage.title:
            stage_marks.append(Block(kind="title", text=Text(stage.title)))
        if stage.author:
            stage_marks.append(Block(kind="author", text=Text(stage.author)))
        blocks = stage_marks + blocks

    return Document(
        blocks=tuple(blocks),
        meta=meta,
        warnings=tuple(warnings),
        stage=stage,
    )
