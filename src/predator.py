import math
import random

import pygame

PREDATOR_COLOR = (255, 90, 90)

# Body and movement
RADIUS = 9
SPEED = 2.1
VISION = 100.0
HUNGRY_BELOW = 90.0  # a well-fed predator stops chasing

# Energy settings
START_ENERGY = 100.0
MAX_ENERGY = 200.0
DRAIN = 0.07
EAT_GAIN = 45.0

# Reproduction settings
REPRODUCE_THRESHOLD = 160.0
REPRODUCE_COST = 90.0
CHILD_ENERGY = 70.0


class Predator:
    def __init__(self, x, y, energy=START_ENERGY):
        self.x = x
        self.y = y
        self.radius = RADIUS
        self.angle = random.uniform(0, 2 * math.pi)
        self.energy = energy

    @property
    def is_alive(self):
        return self.energy > 0

    def find_nearest_prey(self, creatures):
        nearest = None
        nearest_distance = VISION
        for prey in creatures:
            distance = math.hypot(prey.x - self.x, prey.y - self.y)
            if distance < nearest_distance:
                nearest = prey
                nearest_distance = distance
        return nearest

    def update(self, width, height, creatures):
        self.energy -= DRAIN

        target = None
        if self.energy < HUNGRY_BELOW:
            target = self.find_nearest_prey(creatures)
        if target is not None:
            # Chase the closest creature we can see
            self.angle = math.atan2(target.y - self.y, target.x - self.x)
        else:
            self.angle += random.uniform(-0.3, 0.3)

        self.x += math.cos(self.angle) * SPEED
        self.y += math.sin(self.angle) * SPEED

        # Bounce off the walls
        if self.x < self.radius:
            self.x = self.radius
            self.angle = math.pi - self.angle
        elif self.x > width - self.radius:
            self.x = width - self.radius
            self.angle = math.pi - self.angle
        if self.y < self.radius:
            self.y = self.radius
            self.angle = -self.angle
        elif self.y > height - self.radius:
            self.y = height - self.radius
            self.angle = -self.angle

    def can_eat(self, prey):
        distance = math.hypot(self.x - prey.x, self.y - prey.y)
        return distance <= self.radius + prey.radius

    def eat(self, prey):
        self.energy = min(MAX_ENERGY, self.energy + EAT_GAIN)
        prey.energy = 0  # the prey dies and is removed this step

    def can_reproduce(self):
        return self.energy >= REPRODUCE_THRESHOLD

    def reproduce(self):
        self.energy -= REPRODUCE_COST
        return Predator(self.x, self.y, energy=CHILD_ENERGY)

    def draw(self, screen):
        pygame.draw.circle(
            screen,
            PREDATOR_COLOR,
            (int(self.x), int(self.y)),
            self.radius,
        )
        
        