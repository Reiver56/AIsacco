from pathlib import Path

import numpy as np


def load_demos(folder: Path) -> dict[str, np.ndarray]:
    """Read every episode in the folder and put them together in one dataset.

    obs (N, 94), actions (N, 2), rewards (N,) and episode (N,): the episode number
    of each step, so we can split train and validation by episode, not by step.
    """
    files = sorted(Path(folder).glob("episode_*.npz"))
    if not files:
        raise FileNotFoundError(f"no episodes in {folder}")
    parts = {"obs": [], "actions": [], "rewards": [], "episode": []}
    for number, file in enumerate(files):
        with np.load(file) as data:
            parts["obs"].append(data["obs"])
            parts["actions"].append(data["actions"])
            parts["rewards"].append(data["rewards"])
            parts["episode"].append(np.full(len(data["actions"]), number))
    return {name: np.concatenate(arrays) for name, arrays in parts.items()}
