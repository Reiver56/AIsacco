import numpy as np

from env.isaac_env import IsaacEnv
from env.observation import OBS_SIZE


class FakePad:
    """Records what the env asks, instead of sending it to a game."""

    def __init__(self) -> None:
        self.actions = []
        self.resets = 0

    def act(self, move: int, shoot: int) -> None:
        self.actions.append((move, shoot))

    def reset_run(self, hold: float = 0.1) -> None:
        self.resets += 1

    def release(self) -> None:
        pass


def state(frame, hearts=6, enemy_hp=()):
    return {
        "frame": frame,
        "player": {"x": 320, "y": 280, "vx": 0.0, "vy": 0.0, "hearts": hearts, "max_hearts": 6},
        "room": {"x1": 60, "y1": 140, "x2": 580, "y2": 420, "clear": False},
        "enemies": [
            {"type": 10, "x": 400, "y": 280, "vx": 0, "vy": 0, "hp": hp} for hp in enemy_hp
        ],
        "projectiles": [],
    }


START = {"event": "game_started", "continued": False, "seed": "NLPW KLHX"}


def make_env(messages, **kwargs):
    kwargs.setdefault("state_timeout", 0.2)  # short, so a stuck test does not wait 5 seconds
    return IsaacEnv(FakePad(), iter(messages), **kwargs)


def test_spaces_have_the_right_shape():
    env = make_env([])
    assert env.action_space.nvec.tolist() == [9, 9]
    assert env.observation_space.shape == (OBS_SIZE,)


def test_reset_skips_old_states_and_waits_for_the_event():
    env = make_env([state(500), state(504), START, state(1)])
    obs, info = env.reset()
    assert env._pad.resets == 1
    assert env._state["frame"] == 1  # the states of the old run are skipped
    assert obs.shape == (OBS_SIZE,)


def test_step_sends_the_action_and_gives_a_reward():
    env = make_env([START, state(1, enemy_hp=[10]), state(5, enemy_hp=[7])])
    env.reset()
    obs, reward, terminated, truncated, info = env.step(np.array([3, 1]))
    assert env._pad.actions == [(3, 1)]
    assert reward > 0  # we removed 3 points of enemy life
    assert not terminated and not truncated


def test_death_ends_the_episode():
    env = make_env([START, state(1, hearts=1), state(5, hearts=0)])
    env.reset()
    _, _, terminated, truncated, _ = env.step(np.array([0, 0]))
    assert terminated
    assert not truncated


def test_time_limit_cuts_the_episode():
    env = make_env([START, state(1), state(5), state(9)], max_steps=2)
    env.reset()
    assert env.step(np.array([0, 0]))[3] is False  # index 3 is truncated
    assert env.step(np.array([0, 0]))[3] is True


def test_stuck_game_cuts_the_episode():
    env = make_env([START, state(1)])  # no state after the reset
    env.reset()
    _, reward, terminated, truncated, info = env.step(np.array([0, 0]))
    assert truncated and not terminated
    assert info["stuck"]
    assert reward == 0.0


def test_frame_skip_waits_for_more_states():
    env = make_env([START, state(1), state(5), state(9)], frame_skip=2)
    env.reset()
    env.step(np.array([0, 0]))
    assert env._state["frame"] == 9  # two states later, not one
