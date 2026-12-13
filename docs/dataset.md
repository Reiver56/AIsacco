# Demo dataset

The demos are my own games, recorded for behaviour cloning (Step 8).
They are not in the repo: `data/` and `*.npz` are in `.gitignore`, and the CI
does not allow them. This file describes the dataset instead.

## How it is recorded

- I play with my own pad on the seed `NLPW KLHX` (first floor, always the same map).
- The mod writes the state and what I press (`input`) about 7.5 times per second
  (`WRITE_EVERY = 4`).
- `scripts/record_demos.py` turns the two sticks into actions with `stick_to_action()`
  (deadzone 0.3) and saves one file per episode.
- An episode is one run: it starts with the `game_started` event and ends with
  death, a new run or Ctrl+C. Episodes shorter than 20 steps are not saved.

See `docs/setup.md` for the commands.

## Files

One file per episode: `data/demos/episode_YYYYMMDD_HHMMSS.npz`.

| Array | Shape | Type | Content |
|-------|-------|------|---------|
| `obs` | (N, 94) | float32 | Observation of each state (`state_to_obs`, see `architecture.md`) |
| `actions` | (N, 2) | int64 | Move and shoot, each from 0 to 8 (0 = idle, 1 = up, clockwise) |
| `rewards` | (N,) | float32 | Reward from state t to state t+1 (`compute_reward`). The last one is 0 |
| `seed` | - | str | Seed of the run |

`load_demos()` in `env/dataset.py` reads all the files and adds `episode`: the
number of the episode of each step. We use it to split train and validation by
whole episodes, never by single steps: two steps in a row are almost the same, so
a random split by step would put the answers of the validation in the train set.

## Statistics

Updated with `python -m scripts.demo_stats`.

| Date | Episodes | Steps | Hours |
|------|----------|-------|-------|
| 2026-12-12 | 1 | 697 | 0.03 |

Action shares (2026-12-12, 1 episode):

| Action | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|--------|---|---|---|---|---|---|---|---|---|
| Move | 51% | 6% | 0% | 13% | 2% | 9% | 1% | 15% | 2% |
| Shoot | 48% | 4% | 1% | 12% | 0% | 8% | 0% | 26% | 0% |

The reward of the first episode is +3.1. The random agent of Step 6 gets
between -15 and -18.

## Things to know

- **Unbalanced classes.** About half of the steps are "idle" and diagonals are rare.
  A network that always says "idle" would be right half of the time, so in Step 8
  we look at the accuracy of each class, not only the total.
- **Shooting has 4 directions.** Tears go up, right, down or left. Shooting diagonals
  are only short moments when I change direction.
- **Reaction time.** I press after I see something, so an action is a bit late
  compared to its state. In Step 8 we can try to shift the actions by one or two steps.
- **Demos of an average player.** The goal of behaviour cloning is a good starting
  point for PPO, not a perfect player.
