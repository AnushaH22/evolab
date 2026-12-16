import random

from src.creature import Creature
from src.environment import Environment
from src.food import Food
from src.history import History

# Simulation settings
START_CREATURES = 20
START_FOOD = 40
MAX_FOOD = 80
MAX_CREATURES = 300
SAMPLE_INTERVAL = 30  # record graph data every 30 steps (0.5 seconds)

# Dashboard controls
SPEEDS = [1, 2, 4, 8]  # simulation steps per frame
FOOD_LEVELS = [0.25, 0.5, 1.0, 1.5, 2.0]  # multiplies the food spawn chance


class Simulation:
    """Owns the whole world, so main.py only has to draw it."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.paused = False
        self.speed_index = 0
        self.food_index = FOOD_LEVELS.index(1.0)
        self.reset()

    # ----- state -----

    def reset(self):
        self.creatures = [self._new_creature() for _ in range(START_CREATURES)]
        self.foods = [self._new_food() for _ in range(START_FOOD)]
        self.environment = Environment()
        self.history = History()
        self.frame = 0

    def _new_creature(self):
        x = random.randint(20, self.width - 20)
        y = random.randint(20, self.height - 20)
        return Creature(x, y)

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
        elif action == "restart":
            self.reset()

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

        # Spawn new food. The season and the food control decide how often.
        chance = self.environment.spawn_chance * self.food_multiplier
        if len(self.foods) < MAX_FOOD and random.random() < chance:
            self.foods.append(self._new_food())

        # Move, eat and reproduce
        babies = []
        for creature in self.creatures:
            creature.update(self.width, self.height, self.foods)

            for food in self.foods[:]:
                if creature.can_eat(food):
                    creature.eat(food)
                    self.foods.remove(food)

            if creature.can_reproduce():
                if len(self.creatures) + len(babies) < MAX_CREATURES:
                    babies.append(creature.reproduce())

        # Remove the dead and add the newborns
        self.creatures = [c for c in self.creatures if c.is_alive] + babies

        if self.frame % SAMPLE_INTERVAL == 0:
            self.history.record(self.creatures, len(self.foods))
            
            