import math
import random

import pygame

CREATURE_COLOR = (80, 160, 255)
ENERGY_DRAIN = 0.08


class Creature:
    def __init__(self, x, y, speed=2.0, radius=6):
        self.x = x
        self.y = y
        self.speed = speed
        self.radius = radius
        self.angle = random.uniform(0, 2 * math.pi)
        self.energy = 100.0
        self.max_energy = 150.0

    @property
    def is_alive(self):
        return self.energy > 0

    def update(self, width, height):
        # Moving costs energy
        self.energy -= ENERGY_DRAIN

        # Turn slightly so the movement looks natural
        self.angle += random.uniform(-0.3, 0.3)

        # Move forward in the current direction
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed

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
        self.energy = min(self.max_energy, self.energy + food.energy)

    def draw(self, screen):
        pygame.draw.circle(
            screen,
            CREATURE_COLOR,
            (int(self.x), int(self.y)),
            self.radius,
        )
        
        