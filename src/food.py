import pygame

FOOD_COLOR = (90, 220, 120)


class Food:
    def __init__(self, x, y, radius=3, energy=35):
        self.x = x
        self.y = y
        self.radius = radius
        self.energy = energy

    def draw(self, screen):
        pygame.draw.circle(
            screen,
            FOOD_COLOR,
            (int(self.x), int(self.y)),
            self.radius,
        )
        
        