import numpy as np

from env.observation import MAX_ENEMIES, OBS_SIZE, PLAYER_SIZE, state_to_obs


def make_state(enemies=(), projectiles=()):
    return {
        "frame": 1,
        "player": {"x": 320, "y": 280, "vx": 0.0, "vy": 0.0, "hearts": 6, "max_hearts": 6},
        "room": {"x1": 60, "y1": 140, "x2": 580, "y2": 420, "clear": False},
        "enemies": list(enemies),
        "projectiles": list(projectiles),
    }


def test_obs_has_always_the_same_size():
    assert state_to_obs(make_state()).shape == (OBS_SIZE,)
    many = [{"type": 10, "x": 100, "y": 200, "vx": 0, "vy": 0, "hp": 5}] * 20
    assert state_to_obs(make_state(enemies=many)).shape == (OBS_SIZE,)


def test_empty_room_has_only_padding():
    obs = state_to_obs(make_state())
    assert np.all(obs[PLAYER_SIZE:] == 0)


def test_nearest_enemy_comes_first():
    far = {"type": 10, "x": 560, "y": 280, "vx": 0, "vy": 0, "hp": 5}
    near = {"type": 10, "x": 340, "y": 280, "vx": 0, "vy": 0, "hp": 5}
    obs = state_to_obs(make_state(enemies=[far, near]))
    first_dx = obs[PLAYER_SIZE + 1]  # slot 0: present, dx, ...
    assert first_dx == np.float32(20 / 520)  # near is 20 px on the right, room is 520 px wide


def test_too_many_enemies_are_cut():
    many = [{"type": 10, "x": 100, "y": 200, "vx": 0, "vy": 0, "hp": 5}] * 20
    obs = state_to_obs(make_state(enemies=many))
    flags = obs[PLAYER_SIZE : PLAYER_SIZE + MAX_ENEMIES * 6 : 6]  # every "present" flag
    assert np.all(flags == 1)
