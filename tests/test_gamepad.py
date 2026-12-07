import math

import pytest

from env.gamepad import N_ACTIONS, action_to_stick


def test_idle_is_the_middle_of_the_stick():
    assert action_to_stick(0) == (0.0, 0.0)


def test_the_four_main_directions():
    assert action_to_stick(1) == (0.0, 1.0)  # up
    assert action_to_stick(3) == (1.0, 0.0)  # right
    assert action_to_stick(5) == (0.0, -1.0)  # down
    assert action_to_stick(7) == (-1.0, 0.0)  # left


def test_every_direction_has_length_one():
    for action in range(1, N_ACTIONS):
        x, y = action_to_stick(action)
        assert math.hypot(x, y) == pytest.approx(1.0, abs=1e-3)


def test_a_wrong_action_is_refused():
    with pytest.raises(ValueError):
        action_to_stick(9)
