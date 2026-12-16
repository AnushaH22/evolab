import math
import random

from src.creature import Creature
from src.disasters import (
    KINDS,
    METEOR_RADIUS,
    METEORS_PER_SHOWER,
    MIN_POPULATION,
    DisasterState,
)
from src.environment import Environment
from src.food import Food
from src.history import History
from src.predator import Predator

# Simulation settings
START_CREATURES = 20
START_FOOD = 40
MAX_FOOD = 80
MAX_CREATURES = 300
SAMPLE_INTERVAL = 30  # record graph data every 30 steps (0.5 seconds)

# Dashboard controls
SPEEDS = [1, 2, 4, 8]  # simulation steps per frame
FOOD_LEVELS = [0.25, 0.5, 1.0, 1.5, 2.0]  # multiplies the food spawn chance

# Predator settings
START_PREDATORS = 3
MAX_PREDATORS = 12
MIGRATION_DELAY = 1800  # steps without predators before new ones arrive (30 s)
MIGRANTS = 2


class Simulation:
    """Owns the whole world, so main.py only has to draw it."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.paused = False
        self.speed_index = 0
        self.food_index = FOOD_LEVELS.index(1.0)
        self.predators_enabled = True
        self.disasters_enabled = True
        self.reset()

    # ----- state -----

    def reset(self):
        self.creatures = [self._new_creature() for _ in range(START_CREATURES)]
        self.foods = [self._new_food() for _ in range(START_FOOD)]
        self.predators = [self._new_predator() for _ in range(START_PREDATORS)]
        self.environment = Environment()
        self.disasters = DisasterState()
        self.history = History()
        self.frame = 0
        self.steps_without_predators = 0

    def _new_creature(self):
        x = random.randint(20, self.width - 20)
        y = random.randint(20, self.height - 20)
        return Creature(x, y)

    def _new_predator(self):
        x = random.randint(20, self.width - 20)
        y = random.randint(20, self.height - 20)
        return Predator(x, y)

    def _new_food(self):
        x = random.randint(10, self.width - 10)
        y = random.randint(10, self.height - 10)
        return Food(x, y)

    @property
    def speed(self):
        return SPEEDS[self.speed_index]

    @property
    def food_multiplier(self):
        return FOOD_LEVELS[self.food_index]

    @property
    def is_extinct(self):
        return len(self.creatures) == 0

    # ----- controls -----

    def handle_action(self, action):
        if action == "pause":
            self.paused = not self.paused
        elif action == "faster":
            self.speed_index = min(len(SPEEDS) - 1, self.speed_index + 1)
        elif action == "slower":
            self.speed_index = max(0, self.speed_index - 1)
        elif action == "more_food":
            self.food_index = min(len(FOOD_LEVELS) - 1, self.food_index + 1)
        elif action == "less_food":
            self.food_index = max(0, self.food_index - 1)
        elif action == "predators":
            self.predators_enabled = not self.predators_enabled
            if not self.predators_enabled:
                self.predators = []
            else:
                self.predators = [self._new_predator() for _ in range(START_PREDATORS)]
        elif action == "disasters":
            # This only switches AUTOMATIC disasters on or off
            self.disasters_enabled = not self.disasters_enabled
            if not self.disasters_enabled:
                self.disasters.stop()
        elif action == "trigger":
            # Manual disasters always work, even when automatic ones are off
            self.trigger_disaster()
        elif action == "restart":
            self.reset()

    # ----- disasters -----

    def trigger_disaster(self, kind=None):
        """Start a disaster. Picks a random kind unless one is given."""
        kind = kind or random.choice(KINDS)
        if kind == "meteor":
            for _ in range(METEORS_PER_SHOWER):
                x = random.randint(0, self.width)
                y = random.randint(0, self.height)
                self.strike_meteor(x, y)
        elif kind == "drought":
            self.disasters.start("drought")
            # The ground dries up, so half of the existing food disappears
            self.foods = self.foods[: len(self.foods) // 2]
        elif kind == "cold":
            self.disasters.start("cold")
        return kind

    def strike_meteor(self, x, y):
        """Destroy everything inside the blast radius."""

        def outside(thing):
            return math.hypot(thing.x - x, thing.y - y) > METEOR_RADIUS

        self.creatures = [c for c in self.creatures if outside(c)]
        self.predators = [p for p in self.predators if outside(p)]
        self.foods = [f for f in self.foods if outside(f)]
        self.disasters.add_impact(x, y)

    # ----- simulation -----

    def update(self):
        """Called once per drawn frame. Runs several steps at high speed."""
        if self.paused:
            return
        for _ in range(self.speed):
            self.step()

    def step(self):
        self.frame += 1
        self.environment.update()

        # Automatic disasters only strike a population that is big enough to survive them
        can_strike = self.disasters_enabled and len(self.creatures) >= MIN_POPULATION
        if self.disasters.update(can_strike):
            self.trigger_disaster()

        # Spawn new food. The season, the food control and any drought decide how often.
        chance = (
            self.environment.spawn_chance
            * self.food_multiplier
            * self.disasters.food_multiplier
        )
        if len(self.foods) < MAX_FOOD and random.random() < chance:
            self.foods.append(self._new_food())

        # Move, eat and reproduce
        babies = []
        extra_drain = self.disasters.extra_drain
        for creature in self.creatures:
            creature.update(self.width, self.height, self.foods, self.predators)

            # A cold snap makes every creature burn extra energy
            if extra_drain:
                creature.energy -= creature.energy_drain() * extra_drain

            for food in self.foods[:]:
                if creature.can_eat(food):
                    creature.eat(food)
                    self.foods.remove(food)

            if creature.can_reproduce():
                if len(self.creatures) + len(babies) < MAX_CREATURES:
                    babies.append(creature.reproduce())

        self._update_predators()

        # Remove the dead and add the newborns
        self.creatures = [c for c in self.creatures if c.is_alive] + babies

        if self.frame % SAMPLE_INTERVAL == 0:
            self.history.record(self.creatures, len(self.foods), len(self.predators))

    def _update_predators(self):
        pups = []
        for predator in self.predators:
            predator.update(self.width, self.height, self.creatures)

            # Eat at most one creature per step
            for prey in self.creatures:
                if prey.is_alive and predator.can_eat(prey):
                    predator.eat(prey)
                    break

            if predator.can_reproduce() and len(self.predators) + len(pups) < MAX_PREDATORS:
                pups.append(predator.reproduce())

        self.predators = [p for p in self.predators if p.is_alive] + pups

        # If predators die out, a few wander in from outside after a while
        if self.predators_enabled and not self.predators:
            self.steps_without_predators += 1
            if self.steps_without_predators >= MIGRATION_DELAY:
                self.predators = [self._new_predator() for _ in range(MIGRANTS)]
                self.steps_without_predators = 0
        else:
            self.steps_without_predators = 0
            
            