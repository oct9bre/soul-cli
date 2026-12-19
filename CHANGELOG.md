# Changelog

## Unreleased

- External directive plugins: installed packages can register effects in the
  `soul.directives` entry point group. Plugins participate in parsing,
  validation (optional allowed options and a validation hook), and runtime
  resolution; broken or ambiguous plugins are ignored with diagnostics. See
  `docs/plugins.md`.
- Playback pacing now uses an absolute frame deadline instead of accumulated
  relative sleeps, compensating for rendering time and timer overshoot so long
  `type` and `fade` runs stay on schedule without busy-waiting. `fade` resolves
  line and span styles once per line rather than once per frame.
- Strict mypy typing across the package (`py.typed` marker), with no `Any`
  annotations in `src/`.

## 0.3.0

- Story grammar: front matter with `story: true` turns on a narrative layer over
  ordinary Markdown. `title`, `author`, `theme`, and `tempo` stage the document
  in front matter; `#`/`##` become chapter and scene cards, `---` a held scene
  break, and `**Name:** ...` a spoken line with its own voice. Command-line
  `--theme` and `--speed` override front matter. See `docs/story.md`.
- New `glitch` effect: characters scramble and flicker before snapping into
  focus. Options: `duration`, `intensity`, `chars` (single-cell characters, may
  not be empty).
- New `erode` effect: a line holds, then dissolves into dust without changing
  width. Options: `duration`, `hold`, `grain`.
- New `echo` effect: a line returns after itself as fainter copies. Options:
  `times`, `gap`, `decay`.
- New `blink` effect: visible silence, a mark breathing on an empty line then
  clearing. Options: `duration`, `interval`, `mark`.
- New `untype` effect: a typed line is retracted from the end, leaving a mark.
  Options: `hold`, `cps`, `leave`.
- New `strike` effect: a line is drawn through left to right after it appears.
  Options: `hold`, `duration`.
- New `assemble` effect: characters surface in scattered order from grain.
  Options: `duration`, `seed`, `grain`.
- New `flash` effect: hard reverse-video flashes before settling. Options:
  `times`, `interval`.
- New `falter` effect: an uneven typewriter with seeded hesitations. Options:
  `cps`, `hesitation`, `seed`.
- New showcase `examples/showcase/09-gestures.md` exercises the new effects;
  `docs/directives.md` documents every option and fallback.
- New story examples: `examples/service-log-lift-4.md`,
  `examples/balcony-minutes.md`, `examples/signal-timing.md`, and
  `examples/she-called-on-tuesday.md` — four short pieces across different
  forms; together they exercise every directive.
- Default rule: while animating, every text block without a content directive
  types itself in with the `type` effect (`cps=28`, `linger=3`) instead of
  popping into place. Headings, lists, quotes, and code blocks are included;
  directives and story stage cards remain the override.

## 0.2.0

- `fade` gains `to=`, so a line can crossfade from any colour to any other colour.
  With no `to`, each span still settles on its own themed colour.
- New `pulse` effect: the line breathes toward a highlight colour and settles.
  Options: `duration`, `beats`, `colour`.
- New `reveal` effect: a low-contrast mask resolves into the real words from left to
  right. Options: `duration`, `mask`.
- New `sweep` effect: one soft band of light crosses an already visible line.
  Options: `duration`, `colour`.
- Every in-place effect repaints without erasing the line; `reveal` keeps each cell
  in place, including whitespace and wide characters. New effects fall back to
  static text under `mono`, `NO_COLOR`, pipes, and `--instant`.

## 0.1.3

- The typewriter appends each character instead of erasing and repainting the
  line. High `cps` values no longer strobe, and typed lines contain no redraw
  sequences at all.

## 0.1.2

- The cursor is hidden while a document animates and restored on completion or
  interrupt, so it no longer blinks at the end of a fade or the start of the next
  line.
- Seven showcase documents under `examples/showcase/` exercise every directive,
  every option, both argument syntaxes, and the graceful-degradation paths.

## 0.1.1

- `--speed` now changes how long an effect lasts without lowering its frame rate;
  slowing playback adds frames instead of making the fade step.
- Fade frames no longer erase the line before drawing it, removing a blank-frame
  flash on every update.
- `mono` renders `fade` as static text instead of a two-frame `dim` blink.

## 0.1.0

First working release.

- `soul FILE` renders Markdown in the terminal with pacing.
- Three directives: `fade`, `type`, and `pause`, written as `:::` fenced divs.
- Themes: `dark`, `light`, `mono`.
- Automatic static output for pipes, `NO_COLOR`, `TERM=dumb`, and `--instant`.
- `--speed`, `--fps`, `--width`, `--version`.
- Clean `Ctrl-C` handling and explicit exit codes.
