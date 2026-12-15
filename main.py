import random

import pygame

from src.creature import Creature
from src.environment import Environment
from src.food import Food
from src.genes import GENE_LIMITS
from src.stats import average, histogram

# Window settings
WIDTH = 1000
HEIGHT = 600
FPS = 60

# Colors
BACKGROUND = (18, 22, 30)
TEXT_COLOR = (220, 225, 235)
BAR_COLOR = (80, 160, 255)
PANEL_COLOR = (28, 34, 46)
SCARCE_COLOR = (255, 140, 90)
PLENTIFUL_COLOR = (90, 220, 120)

# Simulation settings
START_CREATURES = 20
START_FOOD = 40
MAX_FOOD = 80
MAX_CREATURES = 300

# Histogram panel settings
HIST_WIDTH = 150
HIST_HEIGHT = 50
HIST_BINS = 10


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


def draw_histogram(screen, font, creatures, gene_name, x, y):
    low, high = GENE_LIMITS[gene_name]
    values = [getattr(c.genes, gene_name) for c in creatures]
    counts = histogram(values, low, high, HIST_BINS)
    tallest = max(counts) if counts else 0

    # Panel background and label
    pygame.draw.rect(screen, PANEL_COLOR, (x, y, HIST_WIDTH, HIST_HEIGHT + 22))
    screen.blit(font.render(gene_name, True, TEXT_COLOR), (x + 4, y + 2))

    # One bar per bucket
    bar_width = HIST_WIDTH // HIST_BINS
    for i, count in enumerate(counts):
        if tallest == 0:
            continue
        bar_height = int(HIST_HEIGHT * count / tallest)
        bar_x = x + i * bar_width
        bar_y = y + 22 + (HIST_HEIGHT - bar_height)
        pygame.draw.rect(screen, BAR_COLOR, (bar_x + 1, bar_y, bar_width - 2, bar_height))


def main():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("EvoLab - Artificial Life Simulator")

    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 18)
    small_font = pygame.font.SysFont("consolas", 14)

    creatures = create_creatures(START_CREATURES)
    foods = create_food(START_FOOD)
    environment = Environment()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                # Press R to restart the simulation
                creatures = create_creatures(START_CREATURES)
                foods = create_food(START_FOOD)
                environment = Environment()

        environment.update()

        # Spawn new food. The season decides how often.
        if len(foods) < MAX_FOOD and random.random() < environment.spawn_chance:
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

        # Draw the world
        screen.fill(BACKGROUND)
        for food in foods:
            food.draw(screen)
        for creature in creatures:
            creature.draw(screen)

        # Text statistics
        newest = max((c.generation for c in creatures), default=0)
        line1 = (
            f"Creatures: {len(creatures)}   Food: {len(foods)}   "
            f"Generation: {newest}   (R = restart)"
        )
        line2 = (
            f"Avg speed: {average([c.genes.speed for c in creatures]):.2f}   "
            f"Avg vision: {average([c.genes.vision for c in creatures]):.0f}   "
            f"Avg efficiency: {average([c.genes.efficiency for c in creatures]):.2f}"
        )
        season_color = SCARCE_COLOR if environment.is_scarce else PLENTIFUL_COLOR
        line3 = f"Season: {environment.season_name} ({environment.seconds_left}s left)"

        screen.blit(font.render(line1, True, TEXT_COLOR), (10, 10))
        screen.blit(font.render(line2, True, TEXT_COLOR), (10, 32))
        screen.blit(font.render(line3, True, season_color), (10, 54))

        # Trait distributions (bottom-left corner)
        for i, gene_name in enumerate(GENE_LIMITS):
            draw_histogram(
                screen,
                small_font,
                creatures,
                gene_name,
                10 + i * (HIST_WIDTH + 10),
                HEIGHT - HIST_HEIGHT - 32,
            )

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()