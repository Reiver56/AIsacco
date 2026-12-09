import numpy as np

MAX_ENEMIES = 8  # we keep only the nearest enemies
MAX_PROJECTILES = 8  # and the nearest enemy bullets

PLAYER_SIZE = 6  # x, y, vx, vy, hearts ratio, room clear
ENEMY_SIZE = 6  # present, dx, dy, vx, vy, hp
PROJECTILE_SIZE = 5  # present, dx, dy, vx, vy

OBS_SIZE = PLAYER_SIZE + MAX_ENEMIES * ENEMY_SIZE + MAX_PROJECTILES * PROJECTILE_SIZE

SPEED_SCALE = 10.0  # speeds are small (about -10 to 10), this brings them near -1 to 1
HP_SCALE = 20.0  # enemy life in the first floor is usually under 20


def _player_features(state: dict) -> list[float]:
    """Six numbers about the player. x and y go from 0 to 1 inside the room."""
    player = state["player"]
    room = state["room"]
    width = room["x2"] - room["x1"]
    height = room["y2"] - room["y1"]
    return [
        (player["x"] - room["x1"]) / width,  # 0 = left wall, 1 = right wall
        (player["y"] - room["y1"]) / height,  # 0 = top wall, 1 = bottom wall
        player["vx"] / SPEED_SCALE,
        player["vy"] / SPEED_SCALE,
        player["hearts"] / max(player["max_hearts"], 1),  # max(..., 1) avoids a division by 0
        1.0 if room["clear"] else 0.0,
    ]


def _nearest(entities: list[dict], state: dict, limit: int) -> list[dict]:
    """Return at most `limit` entities, the nearest to the player first."""
    player = state["player"]

    def distance(entity: dict) -> float:
        return (entity["x"] - player["x"]) ** 2 + (entity["y"] - player["y"]) ** 2

    return sorted(entities, key=distance)[:limit]


def _relative(entity: dict, state: dict) -> list[float]:
    """Position and speed of an entity, seen from the player and scaled."""
    player = state["player"]
    room = state["room"]
    width = room["x2"] - room["x1"]
    height = room["y2"] - room["y1"]
    return [
        (entity["x"] - player["x"]) / width,  # from -1 to 1: negative = on the left
        (entity["y"] - player["y"]) / height,  # negative = above
        entity["vx"] / SPEED_SCALE,
        entity["vy"] / SPEED_SCALE,
    ]


def state_to_obs(state: dict) -> np.ndarray:
    """Turn a game state into a vector of OBS_SIZE numbers for the network."""
    obs = _player_features(state)

    enemies = _nearest(state["enemies"], state, MAX_ENEMIES)
    for enemy in enemies:
        obs += [1.0, *_relative(enemy, state), enemy["hp"] / HP_SCALE]
    obs += [0.0] * ENEMY_SIZE * (MAX_ENEMIES - len(enemies))  # padding for the empty slots

    projectiles = _nearest(state["projectiles"], state, MAX_PROJECTILES)
    for projectile in projectiles:
        obs += [1.0, *_relative(projectile, state)]
    obs += [0.0] * PROJECTILE_SIZE * (MAX_PROJECTILES - len(projectiles))

    return np.array(obs, dtype=np.float32)
