# Story Grammar

A plain Markdown file is rendered for reading. A story is rendered for telling.

Soul reads a story from a stage header in the file's front matter:

```markdown
---
story: true
title: The Room That Keeps Its Shape
author: Omar
theme: dark
tempo: 0.9
---
```

| Key | Effect |
| --- | --- |
| `story` | `true` turns on the story grammar. Default: `false`. |
| `title` | Title card at the top of the page. |
| `author` | Byline under the title. |
| `theme` | Default theme (`dark`, `light`, `mono`). `--theme` overrides it. |
| `tempo` | Default playback multiplier, `0.1`–`20.0`. `--speed` overrides it. |

Unknown keys are ignored, so front matter written for other tools is harmless.
A bad value for a known key prints a warning on stderr and falls back to the
default instead of stopping the reading.

## Stage marks

When `story: true`, structures Markdown already has become directions. Ordinary
paragraphs and other text blocks still type in by default; these stage marks
replace that default for the blocks they name:

| Markdown | On the page |
| --- | --- |
| `# Heading` | Chapter card: centred, fades in over `1.0s`, held `0.6s` |
| `## Heading` | Scene card: centred, fades in over `0.6s`, held `0.3s` |
| `###` and below | Ordinary subheading, left-aligned |
| `---` | Scene break: `0.7s` of silence, a centred `· · ·`, then `0.7s` more |
| `**Name:** text` | Spoken line: the speaker's name gets its own style and `0.15s` of breath before it |
| `title` / `author` | Title card: centred title fades in over `1.4s`, held `1.0s`, then the byline |

Every duration scales with `--speed` (or `tempo`) and is skipped with
`--instant` or when colour and animation are unavailable. In static output the
words are unchanged; the marks are spacing and styling only.

## Directives inside a story

The story grammar is the default staging, and directives still win on the block
that carries them. Wrapping a chapter heading in `::: type` types it instead of
fading it. `::: pause` is still silence between blocks. A paragraph with no
directive types in by default, as it does outside a story. Everything in
[directives.md](directives.md) works unchanged.

## Trying it

```bash
soul examples/story.md
```

`examples/story.md` is a short piece that uses the title card, chapter and scene
cards, a scene break, a spoken line, and ordinary directives together.
