import random

import pygame

from src.creature import Creature
from src.food import Food

# Window settings
WIDTH = 1000
HEIGHT = 600
FPS = 60

# Colors
BACKGROUND = (18, 22, 30)
TEXT_COLOR = (220, 225, 235)

# Simulation settings
START_CREATURES = 20
START_FOOD = 40
MAX_FOOD = 80
FOOD_SPAWN_CHANCE = 0.10  # chance per frame
MAX_CREATURES = 300


def create_creatures(count):
    creatures = []
    for _ in range(count):
        x = random.randint(20, WIDTH - 20)
        y = random.randint(20, HEIGHT - 20)
        creatures.append(Creature(x, y))
    return creatures


def spawn_food():
    x = random.randint(10, WIDTH - 10)
    y = random.randint(10, HEIGHT - 10)
    return Food(x, y)


def create_food(count):
    return [spawn_food() for _ in range(count)]


def average(creatures, gene_name):
    if not creatures:
        return 0.0
    total = sum(getattr(c.genes, gene_name) for c in creatures)
    return total / len(creatures)


def main():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("EvoLab - Artificial Life Simulator")

    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 18)

    creatures = create_creatures(START_CREATURES)
    foods = create_food(START_FOOD)
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                # Press R to restart the simulation
                creatures = create_creatures(START_CREATURES)
                foods = create_food(START_FOOD)

        # Spawn new food over time
        if len(foods) < MAX_FOOD and random.random() < FOOD_SPAWN_CHANCE:
            foods.append(spawn_food())

        # Update creatures, let them eat, and let them reproduce
        babies = []
        for creature in creatures:
            creature.update(WIDTH, HEIGHT, foods)

            for food in foods[:]:
                if creature.can_eat(food):
                    creature.eat(food)
                    foods.remove(food)

            if creature.can_reproduce():
                if len(creatures) + len(babies) < MAX_CREATURES:
                    babies.append(creature.reproduce())

        # Remove dead creatures and add the newborns
        creatures = [c for c in creatures if c.is_alive] + babies

        # Draw everything
        screen.fill(BACKGROUND)
        for food in foods:
            food.draw(screen)
        for creature in creatures:
            creature.draw(screen)

        line1 = f"Creatures: {len(creatures)}   Food: {len(foods)}   (R = restart)"
        line2 = (
            f"Avg speed: {average(creatures, 'speed'):.2f}   "
            f"Avg vision: {average(creatures, 'vision'):.0f}   "
            f"Avg efficiency: {average(creatures, 'efficiency'):.2f}"
        )
        screen.blit(font.render(line1, True, TEXT_COLOR), (10, 10))
        screen.blit(font.render(line2, True, TEXT_COLOR), (10, 32))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
    
    