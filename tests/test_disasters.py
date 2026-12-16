from src.creature import Creature
from src.disasters import (
    DURATIONS,
    IMPACT_FRAMES,
    METEOR_RADIUS,
    MIN_GAP,
    MIN_POPULATION,
    DisasterState,
)
from src.food import Food
from src.predator import Predator
from src.simulation import Simulation


def make_sim():
    return Simulation(1100, 700)


def test_first_disaster_is_not_immediate():
    assert DisasterState().countdown >= MIN_GAP


def test_meteor_destroys_everything_inside_the_blast():
    sim = make_sim()
    sim.creatures = [Creature(500, 300), Creature(500 + METEOR_RADIUS - 5, 300)]
    sim.predators = [Predator(510, 310)]
    sim.foods = [Food(495, 305)]
    sim.strike_meteor(500, 300)
    assert sim.creatures == []
    assert sim.predators == []
    assert sim.foods == []


def test_meteor_spares_everything_outside_the_blast():
    sim = make_sim()
    far = Creature(500 + METEOR_RADIUS + 50, 300)
    sim.creatures = [Creature(500, 300), far]
    sim.strike_meteor(500, 300)
    assert sim.creatures == [far]


def test_meteor_impact_ring_disappears_after_a_while():
    sim = make_sim()
    sim.strike_meteor(500, 300)
    assert len(sim.disasters.impacts) == 1
    for _ in range(IMPACT_FRAMES):
        sim.step()
    assert sim.disasters.impacts == []


def test_drought_removes_half_the_food():
    sim = make_sim()
    sim.foods = [Food(10 * i, 10) for i in range(40)]
    sim.trigger_disaster("drought")
    assert len(sim.foods) == 20
    assert sim.disasters.active == "drought"


def test_no_food_grows_during_a_drought():
    sim = make_sim()
    sim.foods = []
    sim.trigger_disaster("drought")
    for _ in range(100):
        sim.step()
    assert sim.foods == []


def test_drought_ends_by_itself():
    sim = make_sim()
    sim.trigger_disaster("drought")
    for _ in range(DURATIONS["drought"]):
        sim.step()
    assert sim.disasters.active is None


def test_cold_snap_burns_extra_energy():
    sim = make_sim()
    sim.predators = []
    sim.foods = []
    creature = Creature(500, 300, energy=100)
    sim.creatures = [creature]
    sim.step()
    normal_loss = 100 - creature.energy

    creature.energy = 100
    sim.trigger_disaster("cold")
    sim.step()
    cold_loss = 100 - creature.energy
    assert cold_loss > normal_loss * 1.4


def test_cold_snap_ends_by_itself():
    sim = make_sim()
    sim.trigger_disaster("cold")
    for _ in range(DURATIONS["cold"]):
        sim.step()
    assert sim.disasters.active is None


def test_automatic_disaster_strikes_when_the_countdown_ends():
    sim = make_sim()
    sim.creatures = [Creature(10 * i, 10) for i in range(MIN_POPULATION)]
    sim.disasters.countdown = 1
    sim.step()
    assert sim.disasters.active is not None or sim.disasters.impacts


def test_automatic_disasters_wait_for_a_big_enough_population():
    sim = make_sim()
    sim.creatures = [Creature(10 * i, 10) for i in range(MIN_POPULATION - 1)]
    sim.disasters.countdown = 1
    sim.step()
    assert sim.disasters.active is None
    assert sim.disasters.impacts == []


def test_automatic_disasters_can_be_switched_off():
    sim = make_sim()
    sim.handle_action("disasters")
    assert not sim.disasters_enabled
    sim.disasters.countdown = 1
    for _ in range(5):
        sim.step()
    assert sim.disasters.active is None
    assert sim.disasters.impacts == []


def test_switching_disasters_off_stops_the_current_one():
    sim = make_sim()
    sim.trigger_disaster("cold")
    sim.handle_action("disasters")
    assert sim.disasters.active is None


def test_manual_trigger_works_even_when_disasters_are_off():
    sim = make_sim()
    sim.handle_action("disasters")
    sim.handle_action("trigger")
    assert sim.disasters.active is not None or sim.disasters.impacts


def test_restart_clears_the_current_disaster():
    sim = make_sim()
    sim.trigger_disaster("cold")
    sim.handle_action("restart")
    assert sim.disasters.active is None
    