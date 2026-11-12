import time
from rich.live import Live

with Live("Starting...", refresh_per_second=10) as live:
    for i in range(1, 6):
        time.sleep(1)
        live.update(f"Count: {i}")
