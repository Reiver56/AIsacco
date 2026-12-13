import math

import pytest

from env.gamepad import N_ACTIONS, GamepadController, action_to_stick, stick_to_action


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


def test_stick_to_action_goes_back_to_the_same_action():
    for action in range(N_ACTIONS):
        assert stick_to_action(*action_to_stick(action)) == action


def test_small_stick_is_idle():
    assert stick_to_action(0.1, -0.2) == 0


def test_stick_snaps_to_the_nearest_direction():
    assert stick_to_action(1.0, 0.2) == 3  # almost right -> right
    assert stick_to_action(-0.9, -0.8) == 6  # down-left


class FakePad:
    """A pad that only remembers what we asked, so tests do not need the game."""

    def __init__(self):
        self.calls = []

    def left_joystick_float(self, x_value_float, y_value_float):
        self.calls.append(("left", x_value_float, y_value_float))

    def right_joystick_float(self, x_value_float, y_value_float):
        self.calls.append(("right", x_value_float, y_value_float))

    def update(self):
        self.calls.append(("update",))

    def reset(self):
        self.calls.append(("reset",))

    def press_button(self, button):
        self.calls.append(("press", button))

    def release_button(self, button):
        self.calls.append(("release", button))


def test_act_sets_both_sticks_and_updates():
    pad = FakePad()
    GamepadController(pad).act(move=1, shoot=3)
    assert pad.calls == [("left", 0.0, 1.0), ("right", 1.0, 0.0), ("update",)]


def test_release_resets_the_pad():
    pad = FakePad()
    GamepadController(pad).release()
    assert pad.calls == [("reset",), ("update",)]


def test_with_block_releases_the_pad_after_an_error():
    pad = FakePad()
    with pytest.raises(RuntimeError), GamepadController(pad):
        raise RuntimeError("crash")
    assert ("reset",) in pad.calls


def test_reset_run_presses_and_releases_the_button():
    pad = FakePad()
    GamepadController(pad, reset_button="R3").reset_run(hold=0)
    assert pad.calls == [("press", "R3"), ("update",), ("release", "R3"), ("update",)]


def test_tap_presses_and_releases_the_button():
    pad = FakePad()
    GamepadController(pad).tap("A", hold=0)
    assert pad.calls == [("press", "A"), ("update",), ("release", "A"), ("update",)]
