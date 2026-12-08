import json
import time
from collections.abc import Iterator
from pathlib import Path

TAG = "[BOT]"


def parse_line(line: str) -> dict | None:
    """Return the game state in a log line, or None if it is not our line"""
    start = line.find(TAG)
    if start == -1:
        return None
    return json.loads(line[start + len(TAG) :])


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
    """Yield the new complete lines. Reopen the file if the game recreates it."""
    first_open = True
    while True:
        if not path.exists():  # the game is not started yet
            time.sleep(poll)
            continue
        buffer = LineBuffer()
        with open(path, encoding="utf-8", errors="replace") as f:
            if first_open:
                f.seek(0, 2)  # skip the old lines, only the first time
                first_open = False
            while True:
                chunk = f.read()
                if chunk:
                    yield from buffer.feed(chunk)
                    continue
                if path.stat().st_size < f.tell():  # the file is shorter: it was recreated
                    break  # leave the with, reopen from the start
                time.sleep(poll)


def is_event(message: dict) -> bool:
    """Events have an "event" key, states do not."""
    return "event" in message


def read_messages(path: Path) -> Iterator[dict]:
    """Yield every [BOT] message, states and events, in the order they arrive."""
    for line in follow(path):
        message = parse_line(line)
        if message is not None:
            yield message


def read_states(path: Path) -> Iterator[dict]:
    """Yield the game states in real time."""
    for message in read_messages(path):
        if not is_event(message):
            yield message
