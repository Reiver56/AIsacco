import time

from env import window
from env.gamepad import GamepadController
from env.log_reader import is_event, read_messages
from env.paths import find_log

N_RESETS = 20


def wait_for_start(messages, timeout: float) -> dict | None:
    """Read messages until a game_started event arrives. Return None if it is too late."""
    start = time.perf_counter()
    for message in messages:
        if is_event(message) and message["event"] == "game_started":
            return message
        if time.perf_counter() - start > timeout:
            return None


def reset_and_wait(pad, messages, attempts: int = 3, wait: float = 5) -> tuple[dict | None, int]:
    """Press the reset button and wait for the event. Try again if it does not arrive."""
    for attempt in range(1, attempts + 1):
        if not window.is_game_in_front():
            window.focus_game()
            time.sleep(0.5)  # give the game a moment to see the focus
        pad.reset_run(hold=0.3)
        event = wait_for_start(messages, wait)
        if event is not None:
            return event, attempt
    return None, attempts


def run(pad) -> None:
    messages = read_messages(find_log())
    next(messages)  # open the log and go to its end, so we do not miss the event
    seeds = []
    print("Bringing Isaac to the front...")
    if not window.focus_game():
        print("could not bring Isaac to the front, we stop")
        return
    time.sleep(1)
    for i in range(1, N_RESETS + 1):
        started = time.perf_counter()
        event, attempts = reset_and_wait(pad, messages)
        if event is None:
            print(f"reset {i}: no game_started event after {attempts} tries, we stop")
            break
        seeds.append(event["seed"])
        seconds = time.perf_counter() - started
        print(f"reset {i}: seed {event['seed']}, {seconds:.1f} s, {attempts} try")
        time.sleep(2)  # let the new run settle before the next reset
    print("done:", len(seeds), "resets, different seeds:", set(seeds))


def main() -> None:
    """Create a new pad. It works only if Isaac starts after this script (see docs/setup.md)."""
    with GamepadController() as pad:
        run(pad)


if __name__ == "__main__":
    main()
