DAMAGE_REWARD = 0.1  # for each point of enemy life we remove
HIT_PENALTY = 1.0  # for each half heart we lose
CLEAR_REWARD = 5.0  # when the room becomes clear
DEATH_PENALTY = 10.0  # when the player dies
STEP_PENALTY = 0.01  # every step, so the agent does not waste time


def _enemy_life(state: dict) -> float:
    """Total life of all enemies in the room."""
    return sum(enemy["hp"] for enemy in state["enemies"])


def compute_reward(prev: dict, curr: dict) -> float:
    """Reward for going from the state prev to the state curr."""
    reward = -STEP_PENALTY

    # Damage: how much enemy life went away. A dead enemy leaves the list,
    # so its life counts too. When new enemies appear the difference is negative:
    # max(0, ...) ignores it, new enemies are not a fault of the agent.
    damage = max(0.0, _enemy_life(prev) - _enemy_life(curr))
    reward += DAMAGE_REWARD * damage

    lost = max(0, prev["player"]["hearts"] - curr["player"]["hearts"])
    reward -= HIT_PENALTY * lost

    if curr["room"]["clear"] and not prev["room"]["clear"]:
        reward += CLEAR_REWARD

    if curr["player"]["hearts"] <= 0:
        reward -= DEATH_PENALTY

    return reward
