import time

from env.gamepad import GamepadController

STEP_SECONDS = 1.0  # how long we keep each direction


def main() -> None:
    print("Click on the Isaac window, we start in 5 seconds...")
    time.sleep(5)
    with GamepadController() as pad:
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
    print("Done, the pad is released")


if __name__ == "__main__":
    main()
