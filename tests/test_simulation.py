from src.simulation import (
    FOOD_LEVELS,
    SAMPLE_INTERVAL,
    SPEEDS,
    START_CREATURES,
    Simulation,
)


def make_sim():
    return Simulation(1100, 700)


def test_simulation_starts_with_creatures_and_food():
    sim = make_sim()
    assert len(sim.creatures) == START_CREATURES
    assert len(sim.foods) > 0


def test_update_runs_one_step_at_normal_speed():
    sim = make_sim()
    sim.update()
    assert sim.frame == 1


def test_faster_runs_more_steps_per_update():
    sim = make_sim()
    sim.handle_action("faster")
    sim.update()
    assert sim.frame == SPEEDS[1]


def test_paused_simulation_does_not_move():
    sim = make_sim()
    sim.handle_action("pause")
    sim.update()
    assert sim.frame == 0
    sim.handle_action("pause")
    sim.update()
    assert sim.frame == 1


def test_speed_stays_within_limits():
    sim = make_sim()
    for _ in range(20):
        sim.handle_action("faster")
    assert sim.speed == SPEEDS[-1]
    for _ in range(20):
        sim.handle_action("slower")
    assert sim.speed == SPEEDS[0]


def test_food_level_stays_within_limits():
    sim = make_sim()
    for _ in range(20):
        sim.handle_action("more_food")
    assert sim.food_multiplier == FOOD_LEVELS[-1]
    for _ in range(20):
        sim.handle_action("less_food")
    assert sim.food_multiplier == FOOD_LEVELS[0]


def test_history_is_recorded_at_the_sample_interval():
    sim = make_sim()
    for _ in range(SAMPLE_INTERVAL):
        sim.step()
    assert len(sim.history.population) == 1


def test_restart_resets_everything():
    sim = make_sim()
    for _ in range(100):
        sim.step()
    sim.handle_action("restart")
    assert sim.frame == 0
    assert len(sim.creatures) == START_CREATURES
    assert len(sim.history.population) == 0


def test_extinct_simulation_keeps_running():
    sim = make_sim()
    sim.creatures = []
    for _ in range(SAMPLE_INTERVAL):
        sim.step()
    assert sim.is_extinct
    
    