import time
from rich.live import Live
from rich.text import Text

frames = []

for i in range(0, 101, 5):
    value = int(30 + (i / 100) * 225)
    color = f"rgb({value},{value},{value})"
    frames.append(Text("SOUL", style=color))

with Live(frames[0], refresh_per_second=30) as live:
    for frame in frames:
        live.update(frame)
        time.sleep(0.05)
