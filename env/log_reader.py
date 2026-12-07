import json
import time
from collections.abc import Iterator
from pathlib import Path

TAG = "[BOT]"

def parse_line(line: str) -> dict | None:
    """Return the game state in a log line, or None if it is not our line"""
    start = line.find(TAG)
    if start == -1: return None
    return json.loads(line[start + len(TAG):])

class LineBuffer:
    """Collect pieces of text and give back only the complete line"""
    def __init__(self) -> None:
        self._rest = ""
    def feed(self, text: str) -> list[str]:
        text = self._rest + text
        lines = text.split("\n")
        self._rest = lines.pop()
        return lines
    
def follow(path: Path, poll: float = 0.01) -> Iterator[str]:
    """Yield the new lines that the game writes at the end of the file"""
    buffer = LineBuffer()
    with open(path, encoding="utf-8", errors="replace") as f:
        f.seek(0,2) # go to the end, because we don't need the old lines
        while True:
            chunk = f.read()
            if not chunk: 
                time.sleep(poll)
                continue
            yield from buffer.feed(chunk)

def read_states(path: Path) -> Iterator[dict]:
    """Yield the game states in real time."""
    for line in follow(path):
        state = parse_line(line)
        if state is not None:
            yield state


