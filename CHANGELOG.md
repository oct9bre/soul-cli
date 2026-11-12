# Changelog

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
