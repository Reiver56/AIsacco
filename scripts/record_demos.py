import time
from datetime import datetime
from pathlib import Path

import numpy as np

from env.gamepad import stick_to_action
from env.log_reader import is_event, read_messages
from env.observation import state_to_obs
from env.paths import find_log
from env.reward import compute_reward

DEMO_DIR = Path("data/demos")  # in .gitignore: the demos never go on GitHub
MIN_STEPS = 20  # shorter episodes are noise (a restart, a mistake): we do not save them


def to_action(state: dict) -> tuple[int, int]:
    """The action of the player in this state: (move, shoot), each from 0 to 8."""
    stick = state["input"]
    return stick_to_action(stick["mx"], stick["my"]), stick_to_action(stick["sx"], stick["sy"])


def save_episode(states: list[dict], seed: str, folder: Path) -> Path | None:
    """Save one episode as a .npz file. Return its path, or None if it is too short."""
    if len(states) < MIN_STEPS:
        return None
    obs = np.stack([state_to_obs(s) for s in states])
    actions = np.array([to_action(s) for s in states], dtype=np.int64)
    rewards = [compute_reward(prev, curr) for prev, curr in zip(states, states[1:], strict=False)]
    rewards = np.array([*rewards, 0.0], dtype=np.float32)  # the last state has no next one

    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )  # %f = microseconds: two saves never get the same name
    path = folder / f"episode_{stamp}.npz"
    np.savez_compressed(path, obs=obs, actions=actions, rewards=rewards, seed=seed)
    return path


def report(path: Path | None, steps: int) -> None:
    if path is None:
        print(f"episode skipped ({steps} steps, too short)")
    else:
        print(f"saved {path.name}: {steps} steps, {steps / 7.5 / 60:.1f} min")


def run(folder: Path = DEMO_DIR) -> None:
    """Record your games until Ctrl+C. Play with your own pad."""
    states, seed, dead = [], "unknown", False
    print("Recording: play with your pad, press Ctrl+C here to stop.")
    try:
        for message in read_messages(find_log()):
            if is_event(message):
                if message["event"] == "game_started":  # a new run: close the old episode
                    report(save_episode(states, seed, folder), len(states))
                    states, seed, dead = [], message["seed"], False
                continue
            if dead:
                continue  # after death we wait for the next run
            states.append(message)
            if message["player"]["hearts"] <= 0:
                report(save_episode(states, seed, folder), len(states))
                states, dead = [], True
    except KeyboardInterrupt:  # Ctrl+C: save what we have and stop
        report(save_episode(states, seed, folder), len(states))
    print("recording stopped")


if __name__ == "__main__":
    run()
