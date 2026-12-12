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

# DA CAMBIARE
# stick_to_action fa il contrario di action_to_stick:
# riceve la posizione di uno stick (x, y), ognuna da -1 a 1,
# e restituisce il numero dell'azione più vicina (da 0 a 8).
#
# 1. Deadzone: uno stick vero non torna mai esattamente in (0, 0).
#    Se la distanza dal centro (hypot) è sotto la soglia, lo consideriamo fermo: azione 0.
#
# 2. Angolo: atan2(y, x) dà l'angolo dello stick in radianti, da -pi a pi.
#    0 = destra, pi/2 = su, pi o -pi = sinistra, -pi/2 = giù (cresce in senso antiorario).
#
# 3. Dall'angolo all'azione: action_to_stick usa
#        angolo = pi/2 - (azione - 1) * pi/4
#    quindi giriamo la formula:
#        azione - 1 = (pi/2 - angolo) / (pi/4)
#    e arrotondiamo, così ogni direzione copre uno spicchio di 45 gradi
#    (22,5 gradi per lato attorno al suo angolo).
#
# 4. % 8: la sinistra può arrivare come pi o come -pi.
#    Con pi esce -2, con -pi esce 6: -2 % 8 = 6, quindi in tutti e due i casi
#    si ottiene 6 + 1 = 7 (sinistra).
#
# Esempio: stick in alto a destra (0.7, 0.7) -> angolo pi/4 -> (pi/2 - pi/4) / (pi/4) = 1
#          -> 1 % 8 + 1 = 2 (su-destra).

def stick_to_action(x: float, y: float, deadzone: float = 0.3) -> int:
    """Turn a stick position into the nearest action number (the opposite of action_to_stick)."""
    if math.hypot(x, y) < deadzone:  
        return 0
    angle = math.atan2(y, x) 
    steps = round((math.pi / 2 - angle) / (math.pi / 4))
    return steps % 8 + 1 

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
        """Ask the mod for a new run: tap R3 (the mod restarts with a fixed seed)."""
        self.tap(self._reset_button, hold)

    def release(self) -> None:
        """Put all sticks and buttons back to the middle."""
        self._pad.reset()
        self._pad.update()

    def __enter__(self):
        return self

    def __exit__(self, *args) -> None:
        self.release()  # runs at the end of the with block, also after an error
