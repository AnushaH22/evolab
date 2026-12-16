from src.creature import Creature
from src.predator import (
    CHILD_ENERGY,
    EAT_GAIN,
    HUNGRY_BELOW,
    REPRODUCE_COST,
    REPRODUCE_THRESHOLD,
    Predator,
)
from src.simulation import MAX_PREDATORS, MIGRATION_DELAY, START_PREDATORS, Simulation


def test_predator_can_eat_touching_prey():
    predator = Predator(100, 100)
    prey = Creature(105, 100)
    assert predator.can_eat(prey)


def test_predator_cannot_eat_distant_prey():
    predator = Predator(100, 100)
    prey = Creature(300, 100)
    assert not predator.can_eat(prey)


def test_eating_kills_prey_and_gives_energy():
    predator = Predator(100, 100, energy=50)
    prey = Creature(100, 100)
    predator.eat(prey)
    assert not prey.is_alive
    assert predator.energy == 50 + EAT_GAIN


def test_hungry_predator_chases_visible_prey():
    predator = Predator(100, 100, energy=HUNGRY_BELOW - 10)
    prey = Creature(160, 100)
    predator.update(1100, 700, [prey])
    assert abs(predator.angle) < 0.01  # facing right, toward the prey


def test_full_predator_ignores_prey():
    # A full predator wanders, so its heading changes only slightly
    predator = Predator(500, 300, energy=HUNGRY_BELOW + 50)
    predator.angle = 3.0
    prey = Creature(560, 300)
    predator.update(1100, 700, [prey])
    assert abs(predator.angle - 3.0) <= 0.3 + 1e-9


def test_predator_starves():
    predator = Predator(100, 100, energy=0.01)
    predator.update(1100, 700, [])
    assert not predator.is_alive


def test_predator_reproduction_costs_energy():
    predator = Predator(100, 100, energy=REPRODUCE_THRESHOLD)
    assert predator.can_reproduce()
    child = predator.reproduce()
    assert predator.energy == REPRODUCE_THRESHOLD - REPRODUCE_COST
    assert child.energy == CHILD_ENERGY


def test_creature_flees_from_visible_predator():
    creature = Creature(500, 300)
    predator = Predator(450, 300)  # directly to the left
    creature.update(1100, 700, [], [predator])
    assert abs(creature.angle) < 0.01  # facing right, away from the predator


def test_creature_does_not_see_distant_predator():
    creature = Creature(500, 300)
    creature.genes.vision = 20.0
    predator = Predator(300, 300)
    assert creature.find_nearest_predator([predator]) is None


def test_simulation_starts_with_predators():
    sim = Simulation(1100, 700)
    assert len(sim.predators) == START_PREDATORS


def test_predator_toggle_removes_and_restores_predators():
    sim = Simulation(1100, 700)
    sim.handle_action("predators")
    assert not sim.predators_enabled
    assert sim.predators == []
    sim.handle_action("predators")
    assert sim.predators_enabled
    assert len(sim.predators) == START_PREDATORS


def test_predators_stay_gone_when_disabled():
    sim = Simulation(1100, 700)
    sim.handle_action("predators")
    for _ in range(MIGRATION_DELAY + 10):
        sim.step()
    assert sim.predators == []


def test_new_predators_migrate_in_after_extinction():
    sim = Simulation(1100, 700)
    sim.predators = []
    for _ in range(MIGRATION_DELAY):
        sim.step()
    assert len(sim.predators) > 0


def test_predators_never_exceed_the_limit():
    sim = Simulation(1100, 700)
    sim.predators = [Predator(10, 10, energy=190) for _ in range(MAX_PREDATORS)]
    sim.step()
    assert len(sim.predators) <= MAX_PREDATORS


def test_history_records_predator_counts():
    sim = Simulation(1100, 700)
    sim.history.record(sim.creatures, len(sim.foods), 4)
    assert list(sim.history.predators) == [4]
    
    