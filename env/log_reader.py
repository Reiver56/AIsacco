import time
from collections.abc import Iterator
from pathlib import Path

def follow(path: Path, poll: float = 0.01) -> Iterator[str]:
    """Yield the new lines that the game writes at the end of the file"""
    with open(path, encoding="utf-8", errors="replace") as f:
        f.seek(0,2) # go to the end, because we don't need the old lines
        while True:
            line = f.readlines()
            if not line: 
                time.sleep(poll)
                continue
            yield line

def read_states(path: Path) -> Iterator[dict]:
    """Yield the game states in real time."""
    for line in follow(path):
        state = parse_line(line)
        if state is not None:
            yield state


