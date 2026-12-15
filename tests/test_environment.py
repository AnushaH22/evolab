from src.environment import (
    PLENTIFUL_SPAWN_CHANCE,
    SCARCE_SPAWN_CHANCE,
    SEASON_LENGTH,
    Environment,
)
from src.stats import average, histogram


def test_environment_starts_plentiful():
    env = Environment()
    assert not env.is_scarce
    assert env.spawn_chance == PLENTIFUL_SPAWN_CHANCE


def test_season_switches_to_scarce():
    env = Environment()
    for _ in range(SEASON_LENGTH):
        env.update()
    assert env.is_scarce
    assert env.spawn_chance == SCARCE_SPAWN_CHANCE


def test_season_switches_back():
    env = Environment()
    for _ in range(SEASON_LENGTH * 2):
        env.update()
    assert not env.is_scarce


def test_histogram_counts_values():
    counts = histogram([0.5, 1.5, 1.6, 9.9], 0, 10, bins=10)
    assert counts[0] == 1
    assert counts[1] == 2
    assert counts[9] == 1
    assert sum(counts) == 4


def test_histogram_keeps_edge_values():
    counts = histogram([0, 10], 0, 10, bins=10)
    assert sum(counts) == 2


def test_average_of_empty_list_is_zero():
    assert average([]) == 0.0
    
    