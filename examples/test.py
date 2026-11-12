import time
from rich.console import Console
from rich.text import Text

console = Console()

text = "SOUL"

for i in range(0, 101, 5):
    # Fake opacity by gradually changing the text color
    # from dark -> bright.
    value = int(50 + (i / 100) * 205)

    color = f"rgb({value},{value},{value})"

    frame = Text(text, style=color)

    console.clear()
    console.print(frame, justify="center")

    time.sleep(0.05)
