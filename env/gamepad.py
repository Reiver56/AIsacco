import math
import time

N_ACTIONS = 9  # 0 = idle state 1...8 = eight directions

# Mapping: action number -> direction
#
#   8 1 2        up-left     up      up-right
#   7 0 3        left      idle      right
#   6 5 4        down-left   down    down-right
#
# 0 is the middle of the stick, so nothing happens.
# 1 is up, then the numbers go clockwise.


def action_to_stick(action: int) -> tuple[float, float]:
    """Turn an action number in tuple of float, that is the position (x,y) each from -1 to 1"""
    if not 0 <= action < N_ACTIONS:
        raise ValueError(f"action must be from 0 to {N_ACTIONS - 1}, got {action}")
    if action == 0:
        return (0.0, 0.0)  # do nothing

    # We find the direction with an angle.
    # Imagine a circle with radius 1 around the middle of the stick.
    # If we go from the middle to the border with a given angle,
    # we arrive at a point (x, y):
    #   x = cos(angle)  how far right (negative = left)
    #   y = sin(angle)  how far up (negative = down)
    #
    # The angle 0 points right and it grows counterclockwise:
    #   0 = right, 90 = up, 180 = left, -90 = down
    # Python wants radians: pi / 2 is 90 degrees, pi / 4 is 45 degrees.
    #
    # Action 1 is "up", so we start from 90 degrees.
    # Then we subtract 45 degrees for each next action: this turns clockwise.
    #   action 1 -> 90 (up), 2 -> 45 (up-right), 3 -> 0 (right), 4 -> -45 ...
    angle = math.pi / 2 - (action - 1) * math.pi / 4

    # The point is always on the border of the circle, so its length is 1.
    # This way a diagonal is not faster than a straight line:
    # with (1, 1) the length would be 1.41, here a diagonal is (0.7071, 0.7071).
    # round() removes tiny errors like 6e-17, that should be 0.
    return (round(math.cos(angle), 4), round(math.sin(angle), 4))


class GamepadController:
    """Send actions to the game with a virtual Xbox 360 pad."""

    def __init__(self, pad=None, reset_button=None) -> None:
        if pad is None:
            # vgamepad works only on Windows, so we import it here and not at the top.
            # The tests can pass a fake pad and never import it.
            import vgamepad

            pad = vgamepad.VX360Gamepad()
            reset_button = vgamepad.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_THUMB  # R3
        self._pad = pad
        self._reset_button = reset_button

    def reset_run(self, hold: float = 0.1) -> None:
        """Press R3 for a short time, then release it"""
        self._pad.press_button(button=self._reset_button)
        self._pad.update()
        time.sleep(hold)
        self._pad.release_button(button=self._reset_button)
        self._pad.update()

    def act(self, move: int, shoot: int) -> None:
        """Set both sticks: left to move, right to shoot."""
        move_x, move_y = action_to_stick(move)
        shoot_x, shoot_y = action_to_stick(shoot)
        self._pad.left_joystick_float(x_value_float=move_x, y_value_float=move_y)
        self._pad.right_joystick_float(x_value_float=shoot_x, y_value_float=shoot_y)
        self._pad.update()  # nothing is sent to the game until we call update
        
    def tap(self, button, hold: float = 0.2) -> None:
        """Press a button for a short time, then release it. We use it in the menus."""
        self._pad.press_button(button=button)
        self._pad.update()
        time.sleep(hold)
        self._pad.release_button(button=button)
        self._pad.update()

    def reset_run(self, hold: float = 0.1) -> None:
        """Ask the mod for a new run: tap R3. The mod sees the button only for one frame."""
        self.tap(self._reset_button, hold)

    def release(self) -> None:
        """Put all sticks and buttons back to the middle."""
        self._pad.reset()
        self._pad.update()

    def __enter__(self):
        return self

    def __exit__(self, *args) -> None:
        self.release()  # runs at the end of the with block, also after an error
