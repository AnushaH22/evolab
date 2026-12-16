import math
import random

import pygame

from src.genes import Genes

# Energy settings
START_ENERGY = 100.0
MAX_ENERGY = 150.0
BASE_DRAIN = 0.03
SPEED_DRAIN = 0.01
VISION_DRAIN = 0.0002

# Reproduction settings
REPRODUCE_THRESHOLD = 120.0
REPRODUCE_COST = 60.0
CHILD_ENERGY = 50.0


class Creature:
    def __init__(self, x, y, genes=None, energy=START_ENERGY, generation=1):
        self.x = x
        self.y = y
        self.genes = genes if genes is not None else Genes()
        self.radius = 6
        self.angle = random.uniform(0, 2 * math.pi)
        self.energy = energy
        self.generation = generation

    @property
    def is_alive(self):
        return self.energy > 0

    def energy_drain(self):
        # Fast speed and wide vision cost more energy.
        # A higher efficiency gene reduces the total cost.
        cost = (
            BASE_DRAIN
            + SPEED_DRAIN * self.genes.speed**2
            + VISION_DRAIN * self.genes.vision
        )
        return cost / self.genes.efficiency

    def find_nearest_food(self, foods):
        nearest = None
        nearest_distance = self.genes.vision
        for food in foods:
            distance = math.hypot(food.x - self.x, food.y - self.y)
            if distance < nearest_distance:
                nearest = food
                nearest_distance = distance
        return nearest
    
    
    def find_nearest_predator(self, predators):
        nearest = None
        nearest_distance = self.genes.vision
        for predator in predators:
            distance = math.hypot(predator.x - self.x, predator.y - self.y)
            if distance < nearest_distance:
                nearest = predator
                nearest_distance = distance
        return nearest

    def update(self, width, height, foods, predators=()):
        self.energy -= self.energy_drain()

        danger = self.find_nearest_predator(predators)
        target = self.find_nearest_food(foods)
        if danger is not None:
            # Run directly away from the predator. Safety comes before food.
            self.angle = math.atan2(self.y - danger.y, self.x - danger.x)
        elif target is not None:
            # Turn straight toward the food we can see
            self.angle = math.atan2(target.y - self.y, target.x - self.x)
        else:
            # Nothing in sight, so wander around
            self.angle += random.uniform(-0.3, 0.3)

        self.x += math.cos(self.angle) * self.genes.speed
        self.y += math.sin(self.angle) * self.genes.speed

        # ...the "Bounce off the left and right walls" code stays below, unchanged

        # Bounce off the left and right walls
        if self.x < self.radius:
            self.x = self.radius
            self.angle = math.pi - self.angle
        elif self.x > width - self.radius:
            self.x = width - self.radius
            self.angle = math.pi - self.angle

        # Bounce off the top and bottom walls
        if self.y < self.radius:
            self.y = self.radius
            self.angle = -self.angle
        elif self.y > height - self.radius:
            self.y = height - self.radius
            self.angle = -self.angle

    def can_eat(self, food):
        distance = math.hypot(self.x - food.x, self.y - food.y)
        return distance <= self.radius + food.radius

    def eat(self, food):
        self.energy = min(MAX_ENERGY, self.energy + food.energy)

    def can_reproduce(self):
        return self.energy >= REPRODUCE_THRESHOLD

    def reproduce(self):
        """Pay the energy cost and return a mutated child."""
        self.energy -= REPRODUCE_COST
        child = Creature(
            self.x,
            self.y,
            genes=self.genes.mutate(),
            energy=CHILD_ENERGY,
            generation=self.generation + 1,

        )
        return child

    def color(self):
        # Faster creatures look lighter, slower ones look darker
        low, high = 0.8, 4.0
        t = (self.genes.speed - low) / (high - low)
        t = max(0.0, min(1.0, t))
        return (int(40 + 200 * t), int(120 + 100 * t), 255)

    def draw(self, screen):
        pygame.draw.circle(
            screen,
            self.color(),
            (int(self.x), int(self.y)),
            self.radius,
        )
        
        