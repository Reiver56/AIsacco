# State schema

The mod writes one line in `log.txt` for every frame (see `WRITE_EVERY` in `main.lua`).
Every line has the tag `[BOT] ` and then a JSON object.
The Python reader ignores all the other lines of the log.

## Example

```json
{"frame": 28038, "player": {"x": 320, "y": 380, "vx": 0.0, "vy": 0.0, "hearts": 6, "max_hearts": 6}, "enemies": [{"type": 284, "x": 281, "y": 293, "vx": -1.4, "vy": 0.2, "hp": 5}], "projectiles": [{"x": 282, "y": 292, "vx": -6.8, "vy": 1.8}], "room": {"x1": 60, "y1": 140, "x2": 580, "y2": 420, "clear": false}, "input": {"mx": 1.0, "my": 0.0, "sx": -1.0, "sy": 0.0}}
```

The order of the keys is not fixed.

## Fields

| Field | Meaning |
|-------|---------|
| `frame` | Game frame counter. It does not start from 1 when you continue a saved run |
| `player.x`, `player.y` | Position in game units, rounded to whole numbers |
| `player.vx`, `player.vy` | Speed in units per frame, one decimal |
| `player.hearts` | Red hearts, in half hearts (2 = one full heart) |
| `player.max_hearts` | Red heart containers, in half hearts |
| `enemies` | List of the enemies in the room. It is `[]` when there are none |
| `enemies[].type` | Number of the enemy in the game list |
| `enemies[].x`, `.y`, `.vx`, `.vy` | Position and speed, like the player |
| `enemies[].hp` | Life left |
| `projectiles` | List of the bullets of the enemies. It is `[]` when there are none |
| `projectiles[].x`, `.y`, `.vx`, `.vy` | Position and speed. All the bullets seen so far have speed 7.0 |
| `room.x1`, `room.y1` | Top left corner of the room |
| `room.x2`, `room.y2` | Bottom right corner of the room |
| `room.clear` | `true` when all the enemies are dead |
| `input.mx`, `input.my` | What the player presses to move, from -1 to 1. `my` positive = up |
| `input.sx`, `input.sy` | What the player presses to shoot, from -1 to 1. `sy` positive = up |

## About `input`

The mod reads `input` with `Input.GetActionValue` on the controller of the player,
so it works with the keyboard, a real pad or the virtual pad. We use it to record
demos (Step 7). Things we saw in the log:

- The values are only -1, 0 and 1, also with an analog stick: the game rounds them.
  At rest they are exactly 0.
- Diagonals exist for moving (for example `mx = 1, my = -1`). For shooting they
  appear only for a moment, when the player changes direction: tears go in 4 directions.
- The input of one state shows in the position of the next state, and the player
  slides for some frames after the stick is released. This is why the observation
  has the speed (`vx`, `vy`).

## What is not in the state yet

- Soul hearts and black hearts (only red hearts for now)
- Doors
- The tears of the player
- Enemies that cannot take damage, and enemies still in the spawn animation
  (use `room.clear` as the truth for "the room is clear")

## Events

Not every `[BOT]` line is a state. Lines with an `event` key mark something that happened:

```json
{"event": "game_started", "continued": false, "seed": "ABCD EFGH"}
```

| Field | Meaning |
|-------|---------|
| `event` | Name of the event. For now only `game_started` |
| `continued` | `true` if the run was loaded from a save, `false` if it is new |
| `seed` | Seed of the run, as the game writes it |

## Install the mod

Copy the folder `mod/isaac_bot` in the `mods` folder of the game, for example
`C:\Program Files (x86)\Steam\steamapps\common\The Binding of Isaac Rebirth\mods\isaac_bot`.
The log is in `Documents\My Games\Binding of Isaac Repentance\log.txt`.
To reload the mod without closing the game, open the console with `~` and write `luamod isaac_bot`.