# Soul

A terminal reader that gives Markdown pacing and atmosphere.

Most renderers ask *"how should this text look?"* Soul asks *"how should this
text feel?"* It reads a Markdown file and reveals it at a human pace: a
sentence can arrive slowly, a line can resolve out of the dark, and silence can
be part of the page. It is for journals, letters, memories and stories — writing
where the pauses matter as much as the words.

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

Press `Ctrl+C` to stop at any time. Your terminal is left clean. Every text
block without a directive types itself in character by character; nothing pops
into place.

## What it does

- **Typewriter by default** — when Soul is animating, paragraphs, headings,
  lists, quotes and code type in at a readable pace.
- **Fifteen directives** — `fade`, `type`, `pulse`, `reveal`, `sweep`, `glitch`,
  `erode`, `echo`, `blink`, `untype`, `strike`, `assemble`, `flash`, `falter`
  and `pause`. Write them as Pandoc-style fenced divs or as line-level inline
  tags.
- **Story mode** — with `story: true` in front matter, `#` becomes a chapter
  card, `##` a scene card, `---` a scene break held in silence, and
  `**Name:** ...` a spoken line.
- **Plugins** — installed Python packages can add directives through the
  `soul.directives` entry point group.
- **Still by default when piped** — output is plain text when stdout is not a
  terminal, when `NO_COLOR` is set, when `TERM=dumb`, or with `--instant`.

```bash
soul letter.md > letter.txt      # plain text, no escape codes
soul letter.md --speed 3         # a fast read
soul letter.md --theme light     # light terminal background
cat letter.md | soul -           # read from standard input
```

No network requests, no telemetry, no update checks, and no files written. See
[Privacy and safety](docs/privacy.md).

## Examples

- `examples/letter.md` — the short demo above.
- `examples/story.md` — title card, chapter and scene cards, a scene break and
  a spoken line.
- `examples/service-log-lift-4.md` — a lift engineer's maintenance log for a
  floor that is not on the panel.
- `examples/balcony-minutes.md` — the plants on a balcony hold an emergency
  meeting about being moved.
- `examples/signal-timing.md` — a pedestrian signal narrates an orange, a
  toolbox, and four days of nerve.
- `examples/she-called-on-tuesday.md` — a story with a title card, colour
  effects and a quiet kitchen.
- `examples/showcase/` — pieces that exercise every directive and option; start
  with [`examples/showcase/README.md`](examples/showcase/README.md).

## More

- [Commands and exit codes](docs/commands.md)
- [Directive reference](docs/directives.md)
- [Story grammar](docs/story.md)
- [Directive plugins](docs/plugins.md)
- [Privacy and safety](docs/privacy.md)
- [`VISION.md`](VISION.md), [`DESIGN.md`](DESIGN.md), [`CHANGELOG.md`](CHANGELOG.md)
- [Documentation index](docs/README.md)

## Status

Soul is at **0.3.0**: a reading renderer, not a general animation SDK. The
colour effects look best on a truecolor terminal; `--theme mono` renders colour
effects as plain text while structural effects still animate. A known limit:
`::: fade` fences appear as literal text on GitHub and other strict Markdown
renderers — the prose remains readable, only the effect is lost.

## License

MIT
