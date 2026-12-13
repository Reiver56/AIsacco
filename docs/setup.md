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

## How to run the scripts

Always from the root of the project, as a module:

```powershell
python -m scripts.print_states
```

With `python scripts/print_states.py` Python looks for the modules in `scripts/`,
not in the root, and it does not find `env`.

## 4. Gamepad test

1. Start Isaac and enter a run.
2. Run `python -m scripts.test_gamepad` and click on the game window within 5 seconds.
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
keyboard, the player stays on the keyboard and ignores the virtual pad. So we must
use the pad in the menus. The order matters:

1. Close Isaac.
2. Create the pad first, in a Python session, and keep the session open.
   Only one pad per session: a pad created while Isaac is open is not seen by the game.

   ```python
   import time

   import vgamepad as vg

   from env import window
   from env.gamepad import GamepadController

   pad = GamepadController()
   A = vg.XUSB_BUTTON.XUSB_GAMEPAD_A
   DOWN = vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_DOWN


   def press(button):
       window.focus_game()  # the game reads the pad only when its window is in front
       time.sleep(0.3)
       pad.tap(button)
   ```

3. Start Isaac. Do not touch the keyboard in the game.
4. Move in the menus with `press(A)`, `press(DOWN)` and so on, until a run starts.
5. After this, `pad.reset_run()` and the automatic restarts keep the pad.

The scripts in `scripts/` have a `run(pad)` function: call it from this session, so
they use the pad that the game already knows.

## Isaac must be in front

The game ignores the virtual pad when its window is not in front. It does not pause,
so the log keeps going and it looks like the input is lost. The scripts bring the
window to the front by themselves with `env/window.py`. Do not click on other windows
while a script is running.

## After a change to the Lua mod

The game loads the mod from its own `mods` folder, not from the repo. Copy the file
and reload the mod in the game console (key `~`):

```powershell
$mod = "C:\Program Files (x86)\Steam\steamapps\common\The Binding of Isaac Rebirth\mods\isaac_bot\main.lua"
Copy-Item mod\isaac_bot\main.lua $mod
```

```
luamod isaac_bot
```

## Reset check

With a run in progress, in the same Python session:

```python
from scripts import test_resets

test_resets.run(pad)
```

Expected: 20 lines like `reset 1: seed NLPW KLHX, 1.2 s, 1 try`.

## Random agent check

With a run in progress, in the same Python session:

```python
from scripts import random_agent

random_agent.run(pad, duration=60)  # 1 minute first, then random_agent.run(pad) for 10 minutes
```

Our result (Step 6): 4428 steps in 600 s (7.4 per second), mean step 134 ms,
max lag 0, episodes `{'death': 2, 'time': 1, 'stuck': 0}`.

## Record demos

Play with your own pad: the virtual pad is not needed here.

1. Start the recorder before the run, so it sees the `game_started` event with the seed:

   ```powershell
   python -m scripts.record_demos
   ```

2. In the game console (`~`) write `seed NLPW KLHX`.
3. Play until you die. The next run starts a new episode by itself.
4. Press Ctrl+C in the terminal to stop. The episode in progress is saved.
5. Check the dataset with `python -m scripts.demo_stats`.

Episodes shorter than 20 steps are not saved. See [`dataset.md`](dataset.md).
