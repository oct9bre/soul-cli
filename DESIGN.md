# Soul Design
## Design Document

> "Markdown tells you what was written.
> Soul tries to show how it should feel."

---

# Table of Contents

1. Philosophy
2. Goals
3. Non-Goals
4. Core Principles
5. Architecture
6. Rendering Pipeline
7. Components
8. Effects System
9. Custom Markup
10. Animation Engine
11. Themes
12. Integration
13. Future Ideas

---

# Philosophy

Soul is an emotional renderer for the terminal.

Traditional renderers focus on formatting.

Soul focuses on atmosphere.

Instead of asking:

> "How should this text look?"

Soul asks:

> "How should this text feel?"

The terminal becomes a stage.

Words become actors.

Timing becomes part of the message.

---

# Goals

Soul should make terminal writing feel alive.

It should support:

- emotional typography
- cinematic transitions
- animated text
- ghost memories
- pauses
- silence
- fading
- highlights
- beautiful layouts
- reusable emotional effects

Everything should remain plain text underneath.

---

# Non-Goals

Soul is NOT:

- a note application
- an editor
- a markdown parser replacement
- a TUI framework
- a syntax highlighter

Those problems already have solutions.

Soul exists to render emotion.

---

# Core Principles

## Atmosphere over Decoration

Animations exist to reinforce emotion.

Not to impress.

---

## Minimalism

Silence is part of the interface.

Whitespace matters.

Slow transitions matter.

Nothing should feel noisy.

---

## Terminal Native

Everything should work inside a terminal.

No browser.

No Electron.

No HTML.

No CSS.

Only terminal capabilities.

---

## Composable

Effects should be reusable.

Small effects should combine into larger experiences.

---

# Architecture

```
Markdown File
        │
        ▼
 Markdown Parser
        │
        ▼
 Soul AST
        │
        ▼
 Effect Engine
        │
        ▼
 Animation Engine
        │
        ▼
 Rich Console
        │
        ▼
 Terminal
```

---

# Rendering Pipeline

Input

```
letter.md
```

↓

Markdown parsing

↓

Extract Soul directives

↓

Build render tree

↓

Apply effects

↓

Animate

↓

Display

---

# Components

## Parser

Reads markdown.

Recognizes Soul directives.

Produces render nodes.

---

## Renderer

Responsible for:

- layout
- spacing
- typography
- colors

---

## Animation Engine

Responsible for:

- typing
- fading
- delays
- blinking
- reveals

---

## Effect Engine

Loads reusable effects.

Applies them to render nodes.

---

## Theme Engine

Controls

- colors
- spacing
- typography
- borders
- mood

---

# Effects System

Every effect should be modular.

Example:

```
MemoryFade
```

```
Ghost
```

```
Heartbeat
```

```
Pause
```

```
Confession
```

```
Whisper
```

```
Glitch
```

```
Typewriter
```

```
Reveal
```

```
Rain
```

```
Static
```

Each effect should expose:

```
render(node)
animate(node)
cleanup()
```

---

# Custom Markup

Soul extends Markdown with Pandoc-style fenced divs. A directive wraps the blocks
inside it and changes how they are revealed.

```md
::: fade
Some memories fade.
:::
```

```md
::: type
Deleted words, arriving one at a time.
:::
```

```md
::: pause 1.5
:::
```

These become render nodes. Unknown directives render as ordinary text.

---

# Story Grammar

A story declares itself with front matter: `story: true`, and optionally
`title`, `author`, `theme`, and `tempo`. Once declared, Soul does not add a new
syntax; it gives narrative meaning to the structures Markdown already has:

- `#` and `##` become chapter and scene cards, centred and faded in
- `---` becomes a scene break held in silence around a small ornament
- `**Name:** ...` becomes a spoken line with its own voice and a breath before it
- `title` and `author` become a title card

Directives remain the override layer: a chapter heading wrapped in `::: type` is
typed instead of faded. Every other text block types in by default, so nothing
pops into place. The full reference lives in `docs/story.md`.

---

# Animation Engine

Animations should be time-based.

Not frame-based.

Examples

Typing

```
Hello...
```

Fade

```
████

███

██

█

.
```

Ghost

```
I miss—

I mi—

...
```

Reveal

```
████████

████

Text
```

---

# Themes

Themes control mood.

Examples

## Somewhere Safe

Warm.

Quiet.

Soft reds.

Old paper.

---

## Midnight

Dark.

Minimal.

Slow transitions.

---

## Terminal

Pure monochrome.

No colors.

Maximum compatibility.

---

## Ghost

Low opacity.

Gray palette.

Memory effects.

---

# Integration

Soul should integrate naturally.

Ink

```
ink read diary.md
```

↓

```
Soul.render()
```

---

Echo

```
echo replay diary.echo
```

↓

Replay

↓

Final frame rendered by Soul.

---

Pulse

Incoming live writing

↓

Soul renders both participants.

---

Standalone

```
soul diary.md
```

`preview`, `export`, and multi-file books are future work; v0.1 reads one file.

---

# Future Ideas

- Particle effects
- Rain simulation
- Animated borders
- Interactive memories
- Ambient sound hooks
- SVG export
- GIF recording
- VHS integration
- Live collaborative rendering
- Emotional themes
- Replay synchronization with Echo
- Rich plugin system
- Custom effect packages

---

# Design Philosophy

Rich makes terminals beautiful.

Glow makes Markdown beautiful.

Soul makes memories beautiful.

Soul is not trying to replace either.

It exists for people who believe that software can carry emotion.

Because sometimes...

the way a sentence appears

matters just as much

as the sentence itself.
