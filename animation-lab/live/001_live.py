import time
from rich.console import Console
from rich.live import Live
from rich.text import Text

console = Console()

console.rule("[bold cyan]001: The Frame Loop Mechanics[/bold cyan]")

# 1. Setup a simple, non-fancy target string (KISS rule)
symbol = "X"
total_frames = 20
fps = 30  # Frames per second
frame_duration = 1 / fps  # ~0.033 seconds per frame

# 2. Initialize Live context
# auto_refresh=False gives you total control over EXACTLY when frames render
with Live(Text(""), console=console, auto_refresh=False) as live:
    for frame in range(total_frames):
        # --- A. FRAME PREPARATION ---
        # Build the visual state for this specific frame
        padding = " " * frame
        frame_text = Text(f"{padding}{symbol} [Frame {frame + 1}/{total_frames}]")

        # --- B. UPDATE RENDERABLE ---
        live.update(frame_text)

        # --- C. FORCE REFRESH ---
        # Pushes the frame to the terminal screen immediately
        live.refresh()

        # --- D. PACING (DELTA TIME) ---
        time.sleep(frame_duration)

console.print("\n[bold green]✓ Frame loop complete![/bold green]")
