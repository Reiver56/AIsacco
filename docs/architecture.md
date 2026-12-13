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
| Lua mod | `mod/isaac_bot/main.lua` | 2, 5, 7 | Writes player, enemies, projectiles, room and the input of the player as JSON. Restarts the run on R3 and writes a `game_started` event |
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
| `state_to_obs()` | `env/observation.py` | 6 | Turns a state into a vector of 94 numbers: player, nearest enemies and bullets |
| `compute_reward()` | `env/reward.py` | 6 | Reward from two states in a row: damage, hearts lost, room clear, death |
| `IsaacEnv` | `env/isaac_env.py` | 6 | Gymnasium environment: `reset()` restarts the run, `step()` sends an action and returns the next state |
| Random agent | `scripts/random_agent.py` | 6 | Random actions for 10 minutes, prints speed, lag and episodes |
| `stick_to_action()` | `env/gamepad.py` | 7 | The opposite of `action_to_stick()`: a stick position to the nearest action |
| Demo recorder | `scripts/record_demos.py` | 7 | Reads the log while you play and saves one `.npz` file per episode |
| `load_demos()` | `env/dataset.py` | 7 | Puts all the episodes together, with the episode number of each step |
| Demo stats | `scripts/demo_stats.py` | 7 | Episodes, hours of play, reward and action shares |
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

## Environment

`IsaacEnv` is a normal Gymnasium environment, so the agents (behaviour cloning,
PPO) only call `reset()` and `step()` and know nothing about the log or the pad.

**Actions.** `MultiDiscrete([9, 9])`: move and shoot, each from 0 to 8 (see Actions).

**Observation.** A vector of 94 numbers (`env/observation.py`):

| Part | Size | Numbers |
|------|------|---------|
| Player | 6 | x and y inside the room (0 to 1), vx, vy, hearts / max hearts, room clear |
| Enemies | 8 x 6 | present, dx, dy, vx, vy, hp |
| Bullets | 8 x 5 | present, dx, dy, vx, vy |

We keep only the 8 nearest enemies and bullets. Their position is relative to the
player (dx, dy) and divided by the size of the room. Empty slots are zeros, and the
`present` flag says if a slot is real or empty.

**Reward.** From two states in a row (`env/reward.py`):

| Event | Reward |
|-------|--------|
| Damage to enemies | +0.1 for each point of life |
| Half heart lost | -1 |
| Room becomes clear | +5 |
| Death | -10 |
| Every step | -0.01 |

Known limit: going from a room with enemies to an empty room looks like damage.
We will fix it when the mod exports the room index.

**End of an episode.**

- `terminated`: the player dies (`hearts == 0`). The future is worth 0.
- `truncated`: the time limit (`max_steps`, 2000) or the game is stuck (no state for
  5 seconds, `info["stuck"]`). We cut the episode, it did not really end.

**Reader thread.** A thread reads the log and puts the messages in a queue. The env
takes them with a timeout, so it never waits forever if the game stops writing.
`info["lag"]` is the number of states still in the queue: if it grows, Python is
slower than the game.

**Speed.** One step is one state of the mod: with `WRITE_EVERY = 4` this is about
7.5 steps per second (one state every 133 ms).

## Demos

To record demos you play with your own pad, without the virtual pad. The mod writes
what you press (`input`), and `record_demos` turns the two sticks into our actions
with `stick_to_action()`. The full description of the dataset is in
[`dataset.md`](dataset.md).
