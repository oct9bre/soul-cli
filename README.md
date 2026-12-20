# Soul

**A terminal reader that gives Markdown pacing and atmosphere.**

Most renderers ask *"how should this text look?"* Soul asks *"how should this text feel?"*
It reads a Markdown file and reveals it at a human pace: a sentence can arrive slowly,
a line can resolve out of the dark, and silence can be part of the page.

```
soul letter.md
```

Soul is for journals, letters, memories, and stories — writing where the pauses matter
as much as the words.

## Install

Requires Python 3.10+.

With [pipx](https://pipx.pypa.io/) (recommended for a CLI):

```bash
pipx install git+https://github.com/oct9bre/soul-cli.git
```

Or with pip:

```bash
pip install git+https://github.com/oct9bre/soul-cli.git
```

Try it without installing, using [uv](https://docs.astral.sh/uv/):

```bash
uvx --from git+https://github.com/oct9bre/soul-cli.git soul --help
```

From a checkout for development:

```bash
git clone https://github.com/oct9bre/soul-cli.git
cd soul-cli
python3 -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
```

Verify:

```bash
soul --help
```

The distribution is named `soul-cli`; `pip install soul-cli` will work once it
is published to PyPI.

## Quick start

Create `letter.md`:

```markdown
# The last light

::: fade
I kept the porch light on for a week.
:::

::: type
I told myself it was for you.
:::

::: pause 2
:::

The bulb burned out on Sunday.
```

Read it:

```bash
soul letter.md
```

Press `Ctrl-C` to stop at any time. Your terminal is left clean. Every text block
without a directive types itself in character by character; nothing pops into
place.

## Examples

- `examples/letter.md` — the short demo above.
- `examples/story.md` — a story using the narrative grammar: title card, chapter
  and scene cards, a scene break, and a spoken line.
- `examples/service-log-lift-4.md` — a lift engineer's maintenance log for a
  floor that is not on the panel.
- `examples/balcony-minutes.md` — the plants on a balcony hold an emergency
  meeting about being moved.
- `examples/signal-timing.md` — a pedestrian signal narrates an orange, a
  toolbox, and four days of nerve.
- `examples/she-called-on-tuesday.md` — a story with a title card, colour
  effects, and a quiet kitchen.
- `examples/showcase/` — nine pieces that exercise every directive and option:
  a named-colour spectrum, a slow transmission, a Markdown stress test, a
  deliberately slow lullaby, a light-terminal piece, the edge cases, the colour
  effects, and the departure and gesture effects. Start with
  [examples/showcase/README.md](examples/showcase/README.md).

## Directives

Soul adds fifteen directives, written as Pandoc-style fenced divs. A line-level
inline tag (`[fade:duration=1.2]...[/fade]`) expands to the same block; see
[docs/directives.md](docs/directives.md) for both syntaxes. When Soul is
animating, ordinary text blocks (paragraphs, headings, lists, quotes, and code)
type themselves in with the default `type` effect (`cps=28`, `linger=3`) — a
block only pops into place in static mode. A directive is the override layer:
wrap a block to choose another arrival or to change the typing rate.

| Directive | Effect | Options |
| --- | --- | --- |
| `::: fade` | The line resolves from one colour to another | `duration` (seconds, default `0.6`), `from` (starting colour), `to` (settling colour) |
| `::: type` | Characters arrive one at a time | `cps` (characters/second, default `28`), `linger` (punctuation pause multiplier, default `3`) |
| `::: pulse` | The line breathes toward a highlight colour and settles | `duration` (default `1.2`), `beats` (whole number, default `1`), `colour` (peak colour) |
| `::: reveal` | A mask resolves into the real words, left to right | `duration` (default `0.9`), `mask` (placeholder characters, default `░`) |
| `::: sweep` | One soft band of light crosses an already visible line | `duration` (default `0.9`), `colour` (highlight colour) |
| `::: glitch` | Characters scramble and flicker before snapping into focus | `duration` (default `0.8`), `intensity` (0.01–1.0, default `0.3`), `chars` (noise characters) |
| `::: erode` | A line holds, then dissolves into dust | `duration` (default `1.2`), `hold` (default `0.5`), `grain` (default `·`) |
| `::: echo` | The line returns as fainter copies | `times` (1–12, default `2`), `gap` (default `0.25`), `decay` (0–1, default `0.5`) |
| `::: blink` | A cursor mark waits in the silence, then clears | `duration` (default `1.0`), `interval` (default `0.4`), `mark` (default `▌`) |
| `::: untype` | A typed line is retracted from the end, leaving a mark | `hold` (default `0.8`), `cps` (default `28`), `leave` (default `…`) |
| `::: strike` | A line is drawn through from left to right | `hold` (default `0.6`), `duration` (default `0.8`) |
| `::: assemble` | Characters gather into place in scattered order | `duration` (default `1.0`), `seed` (default `0`), `grain` (default `·`) |
| `::: flash` | One or more hard reverse-video flashes, then settle | `times` (1–12, default `1`), `interval` (default `0.16`) |
| `::: falter` | A nervous typewriter that hesitates and hangs | `cps` (default `14`), `hesitation` (default `3.0`), `seed` (default `0`) |
| `::: pause` | Silence; no content | `duration` (seconds, default `0.8`) |

```markdown
::: fade duration=1.2
Some things take longer to surface.
:::

::: pause 1.5
:::
```

Unknown directives are reported on stderr and rendered as ordinary text. Soul never
drops your words because it did not understand one line.

### Plugin directives

Installed packages can add their own directives through the `soul.directives`
entry point group, without forking Soul. A plugin supplies a directive name and
an effect class; Soul parses, validates, and plays it alongside the built-ins.
See [docs/plugins.md](docs/plugins.md) for the contract and an example.

## Story mode

For narrative, Soul has a small narrative grammar on top of ordinary Markdown.
Declare a story in front matter:

```markdown
---
story: true
title: The Room That Keeps Its Shape
author: Omar
theme: dark
tempo: 0.9
---

# The Lamp

**Mara:** You left the light on again.

---

## After Midnight
```

With `story: true`, `#` becomes a chapter card, `##` a scene card, `---` a scene
break held in silence, and `**Name:** ...` a spoken line with its own voice
style. The title and author become a title card. Directives still work and still
win on the block that carries them. See [docs/story.md](docs/story.md) for the
full reference and timings.

## Options

```
soul [OPTIONS] FILE

  --instant / --animate     Force static or animated output
  -t, --theme [dark|light|mono]
  -s, --speed FLOAT         Playback multiplier (slower = more frames)
  --fps INTEGER             Animation frame rate (default 30)
  -w, --width INTEGER       Override the detected terminal width
  --version
```

Use `-` as `FILE` to read standard input.

## When Soul stays still

Animation is disabled automatically when it would be unhelpful or unwanted:

- output is not a terminal (pipes, files, CI)
- `NO_COLOR` is set
- `TERM=dumb`
- `--instant` is passed

`--animate` forces playback even when piped.

```
soul letter.md > letter.txt      # plain text, no escape codes
soul letter.md --speed 3         # a fast read
soul letter.md --theme light     # light terminal background
```

## Documentation

- [Commands and exit codes](docs/commands.md)
- [Directive reference](docs/directives.md)
- [Directive plugins](docs/plugins.md)
- [Privacy and safety](docs/privacy.md)

## Status

Soul is at **0.3.0**: a reading renderer, not a general animation SDK. The effect
layer is deliberately small so it can be extracted into a public API later, once
real documents have shown what it needs.

Known limitations:

- The colour effects look best on a truecolor terminal whose background matches the
  selected theme (`dark` by default). Without truecolor they fall back to coarse
  steps.
- `--theme mono` renders colour effects (`fade`, `pulse`, `reveal`, `sweep`,
  `glitch`, `flash`) as ordinary text: with no colour there is no gradient or
  flash. Structural effects (`type`, `erode`, `echo`, `blink`, `untype`,
  `strike`, `assemble`, `falter`) still animate because they do not rely on
  colour.
- Effects animate one visual line at a time. A very long paragraph is revealed line
  by line rather than as one block. Plain paragraphs always type by default, so a
  long document takes longer at the same `--speed`; use `--speed` or an explicit
  directive when pacing matters.
- Resizing the terminal mid-animation applies from the next block.
- `::: fade` fences render as literal text on GitHub and other strict Markdown
  renderers. The prose remains readable; only the effect is lost.

## Philosophy

Ink writes. Echo remembers. Soul shows. Pulse connects.

> "Words tell the story. Soul tells you how it felt."

See [VISION.md](VISION.md) for the full idea and [DESIGN.md](DESIGN.md) for the
architecture.

## License

MIT
