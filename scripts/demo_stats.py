import numpy as np

from env.dataset import load_demos
from scripts.record_demos import DEMO_DIR

STATES_PER_SECOND = 7.5  # WRITE_EVERY = 4 in the mod
HEARTS = 4  # index of "hearts / max hearts" in the observation (see observation.py)


def share(values: np.ndarray) -> str:
    """How often each action appears, in percent: '0: 50%, 1: 6%, ...'."""
    numbers, counts = np.unique(values, return_counts=True)
    return ", ".join(
        f"{n}: {100 * c / len(values):.0f}%" for n, c in zip(numbers, counts, strict=False)
    )


def main() -> None:
    data = load_demos(DEMO_DIR)
    episodes = np.unique(data["episode"])
    steps = len(data["actions"])
    print(f"episodes: {len(episodes)}")
    print(f"steps: {steps}, {steps / STATES_PER_SECOND / 3600:.2f} hours of play")

    for number in episodes:
        mask = data["episode"] == number
        length = mask.sum()
        reward = data["rewards"][mask].sum()
        died = data["obs"][mask][-1, HEARTS] == 0  # last step with no hearts left
        end = "death" if died else "stop"
        print(f"  episode {number}: {length} steps, reward {reward:.1f}, {end}")

    print("move: ", share(data["actions"][:, 0]))
    print("shoot:", share(data["actions"][:, 1]))


if __name__ == "__main__":
    main()
