# Setup

## 1. ViGEmBus (virtual gamepad driver)

1. Download the latest installer from the [ViGEmBus releases](https://github.com/nefarius/ViGEmBus/releases).
2. Install it and reboot if asked.

## 2. Python environment

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-windows.txt
```

## 3. Isaac options

- Run the game in windowed mode.
- In `options.ini` (folder `Documents/My Games/Binding of Isaac Repentance/`) set `PauseOnFocusLost=0`, so the game does not pause when you click elsewhere.
- Close Isaac before editing `options.ini`, otherwise the game overwrites your change.
- Use a dedicated save slot so the agent does not touch your real progress.

## 4. Gamepad test

1. Start Isaac and enter a run.
2. Run `python scripts/test_gamepad.py` and click on the game window within 5 seconds.
3. Expected: the character moves right, then left, then shoots upward.

If nothing happens, see the troubleshooting notes below (to be completed while testing).

## Troubleshooting

- `vgamepad` import error: ViGEmBus is not installed or needs a reboot.
- The game ignores the pad: check the controller in Isaac's options menu, and try unplugging other pads.

## Where is log.txt?

The code looks for `log.txt` in the usual folder of your system.
If your game is installed somewhere else, set the `ISAAC_LOG` variable:

```powershell
$env:ISAAC_LOG = "D:\Games\Isaac\log.txt"
```

## Start Isaac with the virtual gamepad

Isaac gives the player to the device that starts the run. If we start it with the
keyboard, the player stays on the keyboard and ignores the virtual pad (we saw
`player uses 0` in the log). So we must use the pad in the menus. The order matters:

1. Close Isaac.
2. Create the pad first, in a Python session (keep it open):

   ```python
   import time
   import vgamepad as vg
   from env.gamepad import GamepadController
   pad = GamepadController()
   A = vg.XUSB_BUTTON.XUSB_GAMEPAD_A
   ```

3. Start Isaac. Do not touch the keyboard in the game.
4. Move in the menus with the pad. The game ignores input when its window is not in
   front, so we wait a few seconds and click on the Isaac window in the meantime:

   ```python
   time.sleep(4); pad.tap(A)
   ```

   Repeat for every menu (`DPAD_UP` and `DPAD_DOWN` to move, `A` to confirm) until a run starts.
5. After this, `pad.reset_run()` and the automatic restarts keep the pad.

If the pad does not move the player, check the log: the debug line must say
`player uses 1`. If it says `0`, the run was started with the keyboard.