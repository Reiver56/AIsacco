# Architecture

![Architecture](architecture.png)

The editable source is [`architecture.drawio`](architecture.drawio).
Green = done, yellow = in progress, dashed grey = still to do.

## How it works

Isaac runs a Lua mod that writes the game state to `log.txt`, one JSON line
per frame. Python reads the log in real time and turns each line into a
state. The agent chooses an action, and a virtual Xbox gamepad sends it back
to the game.

The Lua sandbox has no sockets and no file access, so the log is the only way
to get data out of the game. This is why we read it like a tail.

## Parts

| Part | File | Step | What it does |
|------|------|------|--------------|
| Lua mod | `mod/isaac_bot/main.lua` | 2, 5 | Writes player, enemies, projectiles and room as JSON. Restarts the run on R3 and writes a `game_started` event |
| `log.txt` | game folder | 2 | The channel from the game to Python. It is recreated at every launch |
| `follow()` | `env/log_reader.py` | 3 | Reads the new lines at the end of the log. Reopens the file if it is recreated |
| `LineBuffer` | `env/log_reader.py` | 3 | Gives back only complete lines, so we never parse half a line |
| `parse_line()` | `env/log_reader.py` | 3 | Finds the `[BOT]` tag and turns the JSON into a dict |
| `read_messages()` | `env/log_reader.py` | 5 | Puts the three parts above together: a stream of states and events |
| `is_event()` | `env/log_reader.py` | 5 | Tells events (`game_started`) from states |
| `read_states()` | `env/log_reader.py` | 3 | Like `read_messages()`, but only the states |
| `find_log()` | `env/paths.py` | 3 | Finds `log.txt` on Windows, Mac and Linux, or uses the `ISAAC_LOG` variable |
| `action_to_stick()` | `env/gamepad.py` | 4 | Turns an action number (0 to 8) into a stick position |
| `GamepadController` | `env/gamepad.py` | 4 | Sends the actions to the game with a virtual Xbox pad. It releases the pad when it ends, also after a crash |
| `tap()`, `reset_run()` | `env/gamepad.py` | 5 | Press a button for a short time. `reset_run()` taps R3 to ask for a new run |
| `focus_game()` | `env/window.py` | 5 | Brings the Isaac window to the front: the game ignores the pad without focus |
| `IsaacEnv` | `env/` | 6 | Gymnasium environment: `reset`, `step`, observation, reward |
| Agent | `agents/` | 8-9 | Behaviour cloning first, then PPO |

## Data format

The full list of fields in each state line is in [`state-schema.md`](state-schema.md).

## Update checklist

When a step ends:

1. Change the colour of the parts you finished in `architecture.drawio`.
2. Export `architecture.png` again.
3. Update the progress bar in the main `README.md`.

## Actions

The agent has two outputs, each with 9 choices: one for the left stick (move)
and one for the right stick (shoot).

    8 1 2
    7 0 3
    6 5 4

0 is idle, 1 is up, and the numbers go clockwise.

## Reset

Python taps R3 (right stick click) on the virtual pad. The agent never uses this
button, so it cannot reset by mistake. The mod sees R3 and runs the console command
`seed NLPW KLHX`, so every run starts from the same map. When the new run starts,
the mod writes a `game_started` event and Python knows that a new episode begins.

The mod does not use `Input.IsButtonTriggered`: it is true only for one frame, and
our update (30 times per second) can miss it. It reads `Input.IsButtonPressed`
(true while the button is down) and finds the moment the button goes down by itself.
It reads only the controller that moves the player.
