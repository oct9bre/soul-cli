import time
from rich.console import Console
from rich.live import Live
from rich.text import Text

console = Console()

# 1. Get current terminal width dynamically
term_width = console.width
symbol = "█"

# 2. Movement parameters
start_x = 0
end_x = term_width - 10  # Stop 10 characters before screen edge
fps = 30
frame_delay = 1 / fps

console.rule("[bold cyan]002: Horizontal Linear Movement[/bold cyan]")

with Live("", console=console, refresh_per_second=fps) as live:
    # We move X from start_x to end_x in discrete integer steps
    for x in range(start_x, end_x + 1):
        # Frame construction: spaces before symbol = X position
        padding = " " * x
        frame = Text(f"{padding}{symbol}")
        
        live.update(frame)
        time.sleep(frame_delay)

console.print("[bold green]✓ Movement complete![/bold green]")
