"""Soul's command line surface: one command, explicit exit codes."""

from __future__ import annotations

import os
import sys
from dataclasses import replace
from pathlib import Path

import typer
from rich.console import Console

from soul import __version__
from soul.effects.base import RealClock, RenderContext
from soul.output import SoulConsole, TerminalOutput, detect_capabilities
from soul.parse import MarkupError, parse_markdown
from soul.runtime import play
from soul.theme import THEMES, get_theme

app = typer.Typer(
    add_completion=False,
    help="Read Markdown at a human pace.",
)


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"soul {__version__}")
        raise typer.Exit()


def _read_source(file: Path) -> str:
    if str(file) == "-":
        return sys.stdin.read()
    return file.read_text(encoding="utf-8")


def _silence_broken_pipe() -> None:
    """Point stdout at /dev/null so Python does not complain at shutdown."""
    try:
        devnull = os.open(os.devnull, os.O_WRONLY)
        os.dup2(devnull, sys.stdout.fileno())
    except Exception:
        pass


@app.command()
def main(
    file: str = typer.Argument(
        ...,
        metavar="FILE",
        help="Markdown file to read. Use '-' to read standard input.",
    ),
    instant: bool | None = typer.Option(
        None,
        "--instant/--animate",
        help="Force static output, or force animation even when piped.",
    ),
    theme: str | None = typer.Option(
        None,
        "--theme",
        "-t",
        help="Colour theme: dark, light, or mono. Defaults to the story's "
        "front-matter theme, or dark.",
    ),
    speed: float | None = typer.Option(
        None,
        "--speed",
        "-s",
        min=0.1,
        max=20.0,
        help="Playback multiplier; 2.0 is twice as fast. Defaults to the "
        "story's tempo, or 1.0.",
    ),
    fps: int = typer.Option(
        30,
        "--fps",
        min=1,
        max=120,
        help="Animation frame rate.",
    ),
    width: int | None = typer.Option(
        None,
        "--width",
        "-w",
        min=20,
        max=500,
        help="Wrap width override. Defaults to the detected terminal width.",
    ),
    version: bool = typer.Option(
        False,
        "--version",
        callback=_version_callback,
        is_eager=True,
        help="Show the version and exit.",
    ),
) -> None:
    """Render FILE with Soul's pacing, silence, and reveals."""
    # soft_wrap keeps error messages intact when stderr is captured or piped.
    error_console = Console(stderr=True, highlight=False, soft_wrap=True)

    if theme is not None:
        try:
            get_theme(theme)
        except KeyError:
            error_console.print(
                f"soul: error: unknown theme '{theme}'; "
                f"choose from {', '.join(sorted(THEMES))}",
                style="red",
            )
            raise typer.Exit(2) from None

    path = Path(file)
    try:
        source = _read_source(path)
    except FileNotFoundError:
        error_console.print(f"soul: error: cannot read '{file}': no such file", style="red")
        raise typer.Exit(1) from None
    except IsADirectoryError:
        error_console.print(f"soul: error: '{file}' is a directory", style="red")
        raise typer.Exit(1) from None
    except PermissionError:
        error_console.print(f"soul: error: cannot read '{file}': permission denied", style="red")
        raise typer.Exit(1) from None
    except UnicodeDecodeError:
        error_console.print(f"soul: error: '{file}' is not valid UTF-8", style="red")
        raise typer.Exit(1) from None
    except OSError as exc:
        detail = exc.strerror or str(exc)
        error_console.print(f"soul: error: cannot read '{file}': {detail}", style="red")
        raise typer.Exit(1) from None

    try:
        document = parse_markdown(source)
    except MarkupError as exc:
        error_console.print(f"soul: error: {exc}", style="red")
        raise typer.Exit(1) from None

    for warning in document.warnings:
        error_console.print(f"soul: warning: {warning}", style="yellow")

    # The command line wins over front matter; front matter wins over defaults.
    selected_theme = get_theme(theme or document.stage.theme or "dark")
    resolved_speed = (
        speed
        if speed is not None
        else (document.stage.tempo if document.stage.tempo is not None else 1.0)
    )

    is_tty = sys.stdout.isatty()
    env_allows_color = (
        "NO_COLOR" not in os.environ and os.environ.get("TERM", "") != "dumb"
    )
    color = is_tty and env_allows_color and selected_theme.color

    console = SoulConsole(
        theme=selected_theme.rich_theme(),
        width=width,
        no_color=not color,
        highlight=False,
    )
    capabilities = detect_capabilities(
        console,
        sys.stdout,
        forced_instant=instant,
        env=os.environ,
    )
    if not selected_theme.color:
        capabilities = replace(capabilities, color=False, truecolor=False)

    output = TerminalOutput(
        console,
        sys.stdout,
        capabilities,
        emit_control=capabilities.is_tty or instant is False,
    )
    context = RenderContext(
        output=output,
        theme=selected_theme,
        clock=RealClock(),
        instant=capabilities.instant,
        speed=resolved_speed,
        fps=fps,
        warn=lambda message: error_console.print(
            f"soul: warning: {message}", style="yellow"
        ),
    )

    try:
        play(document, context)
    except BrokenPipeError:
        _silence_broken_pipe()
        raise typer.Exit(0) from None
    except KeyboardInterrupt:
        output.reset()
        raise typer.Exit(130) from None
    except UnicodeEncodeError:
        error_console.print(
            "soul: error: the terminal encoding cannot display this document",
            style="red",
        )
        raise typer.Exit(1) from None


if __name__ == "__main__":
    app()
