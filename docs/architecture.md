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
| Lua mod | `mod/isaac_bot/main.lua` | 2 | Writes player, enemies, projectiles and room as JSON, every frame |
| `log.txt` | game folder | 2 | The channel from the game to Python. It is recreated at every launch |
| `follow()` | `env/log_reader.py` | 3 | Reads the new lines at the end of the log. Reopens the file if it is recreated |
| `LineBuffer` | `env/log_reader.py` | 3 | Gives back only complete lines, so we never parse half a line |
| `parse_line()` | `env/log_reader.py` | 3 | Finds the `[BOT]` tag and turns the JSON into a dict |
| `read_states()` | `env/log_reader.py` | 3 | Puts the three parts above together: a stream of states |
| Gamepad controller | `env/` | 4 | Sends the agent actions as a virtual Xbox gamepad |
| `IsaacEnv` | `env/` | 5-6 | Gymnasium environment: `reset`, `step`, observation, reward |
| Agent | `agents/` | 8-9 | Behaviour cloning first, then PPO |

## Data format

The full list of fields in each state line is in [`state-schema.md`](state-schema.md).

## Update checklist

When a step ends:

1. Change the colour of the parts you finished in `architecture.drawio`.
2. Export `architecture.png` again.
3. Update the progress bar in the main `README.md`.