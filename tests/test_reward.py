import pytest

from env.reward import (
    CLEAR_REWARD,
    DAMAGE_REWARD,
    DEATH_PENALTY,
    HIT_PENALTY,
    STEP_PENALTY,
    compute_reward,
)


def make_state(hearts=6, clear=False, enemy_hp=()):
    return {
        "player": {"hearts": hearts},
        "room": {"clear": clear},
        "enemies": [{"hp": hp} for hp in enemy_hp],
    }


def test_nothing_happens_costs_one_step():
    s = make_state(enemy_hp=[10])
    assert compute_reward(s, s) == pytest.approx(-STEP_PENALTY)


def test_damage_is_rewarded():
    prev = make_state(enemy_hp=[10])
    curr = make_state(enemy_hp=[7])
    assert compute_reward(prev, curr) == pytest.approx(3 * DAMAGE_REWARD - STEP_PENALTY)


def test_new_enemies_are_not_a_penalty():
    prev = make_state(enemy_hp=[])
    curr = make_state(enemy_hp=[10, 10])
    assert compute_reward(prev, curr) == pytest.approx(-STEP_PENALTY)


def test_losing_hearts_is_a_penalty():
    prev = make_state(hearts=6)
    curr = make_state(hearts=5)
    assert compute_reward(prev, curr) == pytest.approx(-HIT_PENALTY - STEP_PENALTY)


def test_clearing_the_room_is_rewarded_once():
    prev = make_state(clear=False)
    curr = make_state(clear=True)
    assert compute_reward(prev, curr) == pytest.approx(CLEAR_REWARD - STEP_PENALTY)
    assert compute_reward(curr, curr) == pytest.approx(-STEP_PENALTY)  # already clear


def test_death_is_a_big_penalty():
    prev = make_state(hearts=1)
    curr = make_state(hearts=0)
    expected = -HIT_PENALTY - DEATH_PENALTY - STEP_PENALTY
    assert compute_reward(prev, curr) == pytest.approx(expected)
