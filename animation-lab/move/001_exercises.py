# Exercise 1: Ping-Pong (The Bouncing Ball)
# ==========================================

# Goal: Make an object move from left to right, hit the right wall, and bounce back to the left wall.

# Target: Terminal width (console.width - 5).

# State variables: You need x (position) and dx (direction/velocity, e.g., 1 for right, -1 for left).

# Logic:

# Update x += dx on every frame.

# If x >= max_x or x <= 0, flip the direction (dx *= -1).

# Run the loop for 100 frames or until it completes 2 full bounces.


import time
from rich import console
from rich.live import Live
from rich.console import Console
from rich.text import Text

console = Console()

symbol = "█"
term_width = console.width

start_x = 0
end_x = term_width - 5 
dx = 1

max_x = term_width * 2

fps = 30
frame_delay = 1 / fps

console.rule("")

with Live("",console=console,refresh_per_second=fps) as live:
    for i in range(-max_x,max_x+1):
        start_x += dx
        if start_x <= end_x:
            padding = " " * start_x 
            frame = Text(f'{padding}{symbol}')
            live.update(frame)
            time.sleep(frame_delay)
        if start_x >= max_x or start_x <= 0:
            start_x -= dx
            padding = " " * start_x 
            frame = Text(f'{padding}{symbol}')
            live.update(frame)
            time.sleep(frame_delay)

console.print("[bold green]✓ Movement complete![/bold green]")















