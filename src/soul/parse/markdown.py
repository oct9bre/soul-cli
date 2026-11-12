"""Markdown to Soul document conversion.

The CommonMark parser does the hard work; Soul only maps its tokens onto a small
block model and extracts the directive fences it understands.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from markdown_it import MarkdownIt
from mdit_py_plugins.container import container_plugin
from mdit_py_plugins.front_matter import front_matter_plugin
from rich.text import Text

from soul.document import Block, Directive, Document
from soul.parse.directives import (
    KNOWN_DIRECTIVES,
    MarkupError,
    parse_directive,
    parse_inline_tag,
    unknown_directive,
    validate_directive,
)
from soul.render.inline import _INLINE_TAG_RE, inline_to_text
from soul.sanitize import clean_source


def _build_parser() -> MarkdownIt:
    md = MarkdownIt("commonmark", {"html": False})
    md.use(front_matter_plugin)
    for name in KNOWN_DIRECTIVES:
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

    def absorb(self, other: "_ListBuilder") -> None:
        self.items.extend(other.items)


def _block(
    kind: str,
    text: Text,
    directives: list[Directive],
    **kwargs: object,
) -> Block:
    return Block(kind=kind, text=text, directives=tuple(directives), **kwargs)  # type: ignore[arg-type]


def _container_name(token_type: str, suffix: str) -> str:
    return token_type[len("container_") : -len(suffix)]


def _line_of(token: object) -> int | None:
    token_map = getattr(token, "map", None)
    if token_map:
        return token_map[0] + 1
    return None


def parse_markdown(source: str) -> Document:
    tokens = _build_parser().parse(clean_source(source))
    blocks: list[Block] = []
    warnings: list[str] = []
    active: list[Directive] = []
    container_marks: list[int] = []
    quote_depth = 0
    list_stack: list[_ListBuilder] = []
    meta: dict[str, object] = {}

    index = 0
    while index < len(tokens):
        token = tokens[index]
        kind = token.type

        if kind == "front_matter":
            meta["raw"] = token.content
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
            text = inline_to_text(getattr(inline, "children", None))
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
            raw_content = getattr(inline, "content", "") if inline else ""
            match = _INLINE_TAG_RE.match(raw_content.strip())
            if match and match.group(1).lower() in KNOWN_DIRECTIVES:
                tag_name = match.group(1).lower()
                params = match.group(2) or ""
                try:
                    dir_obj = parse_inline_tag(tag_name, params)
                    warnings.extend(validate_directive(dir_obj))
                    paragraph_directives.append(dir_obj)
                except Exception:
                    pass

            text = inline_to_text(getattr(inline, "children", None))
            plain = text.plain.strip()
            if plain:
                name = unknown_directive(plain)
                if name is not None:
                    warnings.append(
                        f"unknown directive '::: {name}'; rendering it as text"
                    )
                blocks.append(
                    _block("quote" if quote_depth else "paragraph", text, paragraph_directives)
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

    return Document(blocks=tuple(blocks), meta=meta, warnings=tuple(warnings))
