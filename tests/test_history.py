from src.creature import Creature
from src.history import History


def test_record_saves_population_and_food():
    history = History()
    creatures = [Creature(10, 10), Creature(20, 20)]
    history.record(creatures, 7)
    assert list(history.population) == [2]
    assert list(history.food) == [7]


def test_history_forgets_old_samples():
    history = History(max_samples=5)
    for _ in range(20):
        history.record([Creature(10, 10)], 1)
    assert len(history.population) == 5


def test_relative_change_is_zero_for_starting_genes():
    history = History()
    history.record([Creature(10, 10)], 1)
    assert history.relative_change("speed") == [0.0]


def test_relative_change_shows_increase():
    history = History()
    creature = Creature(10, 10)
    creature.genes.speed = 2.2  # 10% above the starting speed of 2.0
    history.record([creature], 1)
    assert abs(history.relative_change("speed")[0] - 0.1) < 1e-9


def test_empty_population_keeps_last_trait_value():
    history = History()
    creature = Creature(10, 10)
    creature.genes.efficiency = 1.3
    history.record([creature], 1)
    history.record([], 1)
    assert history.traits["efficiency"][-1] == 1.3
    
    