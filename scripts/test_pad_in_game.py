import time

from env import window
from env.gamepad import GamepadController

STEP_SECONDS = 1.0  # how long we keep each direction


def run(pad) -> None:
    """Move and shoot in the 8 directions, then restart the run. Isaac must be in a run."""
    if not window.focus_game():
        print("could not bring Isaac to the front, we stop")
        return
    time.sleep(1)

    print("Moving in 8 directions")
    for move in range(1, 9):
        print("move", move)
        pad.act(move=move, shoot=0)
        time.sleep(STEP_SECONDS)

    print("Shooting in 8 directions")
    for shoot in range(1, 9):
        print("shoot", shoot)
        pad.act(move=0, shoot=shoot)
        time.sleep(STEP_SECONDS)

    pad.release()
    print("Restarting the run")
    pad.reset_run(hold=0.3)


def main() -> None:
    """Create a new pad. It works only if Isaac starts after this script (see docs/setup.md)."""
    with GamepadController() as pad:
        run(pad)
    print("Done, the pad is released")


if __name__ == "__main__":
    main()
