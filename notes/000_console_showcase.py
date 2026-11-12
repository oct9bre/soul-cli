import sys
from rich.console import Console
from rich.panel import Panel
from rich.style import Style
from rich.text import Text

# Initialize Console with auto-highlighting enabled
console = Console(highlight=True)

console.rule("[bold cyan]1. Basic Text Styling & Markup[/bold cyan]")

# Standard Markup (RGB, Hex, backgrounds, composite styles)
console.print("Plain text without styling.")
console.print("Text with [bold red]bold red[/bold red] and [italic blue on yellow]italic blue on yellow background[/italic blue on yellow].")
console.print("TrueColor Hex support: [#ff5733]Burnt Orange[/#ff5733] and [#33ffbd]Mint Green[/#33ffbd].")

console.rule("[bold cyan]2. Inline Style Objects & Links[/bold cyan]")

# Programmatic Style objects and clickable terminal links
warning_style = Style(color="magenta", bold=True, underline=True)
console.print("Applying a composite Style object directly:", style=warning_style)
console.print("Clickable link: [link=https://rich.readthedocs.io]Rich Documentation[/link]")

console.rule("[bold cyan]3. Formatting, Justification & Overflow[/bold cyan]")

# Alignment (justify) and handling overlong text (overflow)
console.print("Right-aligned text", justify="right", style="green")
console.print("Centered text", justify="center", style="bold yellow")

long_text = "VERY_LONG_UNBROKEN_TEXT_LINE_TO_TEST_TERMINAL_OVERFLOW_BEHAVIOR_IN_RICH_CONSOLE"
console.print("Overflow Fold:", style="dim")
console.print(long_text, overflow="fold")
console.print("Overflow Crop:", style="dim")
console.print(long_text, overflow="crop")

console.rule("[bold cyan]4. Highlights, Soft Wraps & Custom Delimiters[/bold cyan]")

# Auto-highlighting (IPs, paths, numbers) and custom delimiters
console.print("Auto-detected IP: 192.168.1.1 and Path: /usr/bin/python")
console.print("Auto-highlighting disabled:", highlight=False)
console.print("Raw IP: 192.168.1.1 and Path: /usr/bin/python")

# Custom separators and end characters (like standard print)
console.print("Item 1", "Item 2", "Item 3", sep=" |⚡| ", end=" <--- End of line!\n")

console.rule("[bold cyan]5. Complex Renderables & STDERR Output[/bold cyan]")

# Printing structured UI components (Renderables)
sample_panel = Panel(
    Text("console.print handles full renderable objects like Panels!", justify="center"),
    title="[bold gold1]Panel Renderable[/bold gold1]",
    border_style="cyan"
)
console.print(sample_panel)

# Directing output to STDERR
console.print("[bold white on red] ERROR [/bold white on red] Direct error message pushed to stderr.", stderr=True)
