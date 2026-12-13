import numpy as np
import pytest

from env.dataset import load_demos
from env.observation import OBS_SIZE


def write_episode(folder, name, steps):
    np.savez_compressed(
        folder / f"episode_{name}.npz",
        obs=np.zeros((steps, OBS_SIZE), dtype=np.float32),
        actions=np.ones((steps, 2), dtype=np.int64),
        rewards=np.zeros(steps, dtype=np.float32),
        seed="NLPW KLHX",
    )


def test_load_puts_the_episodes_together(tmp_path):
    write_episode(tmp_path, "a", 10)
    write_episode(tmp_path, "b", 5)
    data = load_demos(tmp_path)
    assert data["obs"].shape == (15, OBS_SIZE)
    assert data["actions"].shape == (15, 2)
    assert data["episode"].tolist() == [0] * 10 + [1] * 5


def test_load_fails_on_an_empty_folder(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_demos(tmp_path)
