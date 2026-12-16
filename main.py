import pygame

from src.disasters import METEOR_RADIUS
from src.history import MAX_SAMPLES
from src.simulation import Simulation
from src.stats import average
from src.ui import (
    DIM_TEXT,
    GRID_COLOR,
    PANEL_COLOR,
    TEXT_COLOR,
    Button,
    draw_graph,
    draw_histogram,
)

# Window layout: the world on the left, the dashboard panel on the right
WORLD_WIDTH = 900
HEIGHT = 600
PANEL_WIDTH = 300
WINDOW_WIDTH = WORLD_WIDTH + PANEL_WIDTH
FPS = 60

# Colors
BACKGROUND = (18, 22, 30)
SCARCE_COLOR = (255, 140, 90)
PLENTIFUL_COLOR = (90, 220, 120)
WARNING_COLOR = (255, 200, 90)
POPULATION_COLOR = (80, 160, 255)
FOOD_COLOR = (90, 220, 120)
PREDATOR_COLOR = (255, 90, 90)
METEOR_COLOR = (255, 120, 40)
TRAIT_COLORS = {
    "speed": (255, 170, 80),
    "vision": (190, 130, 255),
    "efficiency": (240, 230, 100),
}

# How each ongoing disaster looks: (border and text color, banner text)
DISASTER_STYLE = {
    "drought": ((230, 160, 70), "DROUGHT - no food is growing"),
    "cold": ((120, 200, 255), "COLD SNAP - creatures burn extra energy"),
}

# Dashboard positions (x = left edge of the panel content)
PANEL_X = WORLD_WIDTH + 15
CONTENT_WIDTH = PANEL_WIDTH - 30

# Keyboard shortcuts
KEY_ACTIONS = {
    pygame.K_SPACE: "pause",
    pygame.K_LEFT: "slower",
    pygame.K_RIGHT: "faster",
    pygame.K_DOWN: "less_food",
    pygame.K_UP: "more_food",
    pygame.K_p: "predators",
    pygame.K_d: "disasters",
    pygame.K_t: "trigger",
    pygame.K_r: "restart",
}


def make_buttons():
    layout = [
        ["pause", "slower", "faster"],
        ["less_food", "more_food", "restart"],
        ["predators", "disasters"],
    ]
    gap = 8
    buttons = []
    for row, actions in enumerate(layout):
        # Buttons in a row share the width equally
        width = (CONTENT_WIDTH - gap * (len(actions) - 1)) // len(actions)
        y = 226 + row * 36
        for column, action in enumerate(actions):
            x = PANEL_X + column * (width + gap)
            buttons.append(Button(action, x, y, width, 30))
    return buttons


def button_label(action, sim):
    if action == "pause":
        return "Resume" if sim.paused else "Pause"
    if action == "predators":
        return "Predators: ON" if sim.predators_enabled else "Predators: OFF"
    if action == "disasters":
        return "Disasters: ON" if sim.disasters_enabled else "Disasters: OFF"
    return {
        "slower": "Slower",
        "faster": "Faster",
        "less_food": "Food -",
        "more_food": "Food +",
        "restart": "Restart",
    }[action]


def button_is_active(action, sim):
    if action == "pause":
        return sim.paused
    if action == "predators":
        return sim.predators_enabled
    if action == "disasters":
        return sim.disasters_enabled
    return False


def draw_centered(screen, font, text, color, y):
    surface = font.render(text, True, color)
    screen.blit(surface, (WORLD_WIDTH // 2 - surface.get_width() // 2, y))


def draw_disasters(screen, big_font, sim):
    disasters = sim.disasters

    # Meteor blasts: a ring that grows out to the blast radius
    for impact in disasters.impacts:
        radius = max(6, int(METEOR_RADIUS * impact.progress))
        pygame.draw.circle(screen, METEOR_COLOR, (int(impact.x), int(impact.y)), radius, 3)

    # Drought and cold snap: a colored border and a banner
    if disasters.active:
        color, text = DISASTER_STYLE[disasters.active]
        pygame.draw.rect(screen, color, (0, 0, WORLD_WIDTH, HEIGHT), 4)
        draw_centered(screen, big_font, f"{text} ({disasters.seconds_left}s)", color, 52)


def draw_world(screen, big_font, sim):
    for food in sim.foods:
        food.draw(screen)
    for creature in sim.creatures:
        creature.draw(screen)
    for predator in sim.predators:
        predator.draw(screen)

    draw_disasters(screen, big_font, sim)

    if sim.is_extinct:
        draw_centered(screen, big_font, "EXTINCT - press R to restart", WARNING_COLOR, HEIGHT // 2)
    elif sim.paused:
        draw_centered(screen, big_font, "PAUSED", WARNING_COLOR, 20)


def draw_panel(screen, fonts, sim, buttons):
    font, small_font, big_font = fonts

    # Panel background
    pygame.draw.rect(screen, PANEL_COLOR, (WORLD_WIDTH, 0, PANEL_WIDTH, HEIGHT))
    pygame.draw.line(screen, GRID_COLOR, (WORLD_WIDTH, 0), (WORLD_WIDTH, HEIGHT))

    # Title
    screen.blit(big_font.render("EvoLab", True, TEXT_COLOR), (PANEL_X, 10))

    # Text statistics
    creatures = sim.creatures
    newest = max((c.generation for c in creatures), default=0)
    avg_speed = average([c.genes.speed for c in creatures])
    avg_vision = average([c.genes.vision for c in creatures])
    avg_efficiency = average([c.genes.efficiency for c in creatures])
    env = sim.environment
    season_color = SCARCE_COLOR if env.is_scarce else PLENTIFUL_COLOR

    lines = [
        (f"Creatures: {len(creatures)}  Food: {len(sim.foods)}", TEXT_COLOR),
        (f"Predators: {len(sim.predators)}", PREDATOR_COLOR),
        (f"Generation: {newest}", TEXT_COLOR),
        (f"Avg speed:      {avg_speed:.2f}", TRAIT_COLORS["speed"]),
        (f"Avg vision:     {avg_vision:.0f}", TRAIT_COLORS["vision"]),
        (f"Avg efficiency: {avg_efficiency:.2f}", TRAIT_COLORS["efficiency"]),
        (f"Season: {env.season_name} {env.seconds_left}s", season_color),
        (f"Sim speed: {sim.speed}x  Food: x{sim.food_multiplier}", DIM_TEXT),
    ]
    for i, (text, color) in enumerate(lines):
        screen.blit(font.render(text, True, color), (PANEL_X, 44 + i * 22))

    # Buttons
    for button in buttons:
        button.draw(
            screen,
            small_font,
            button_label(button.action, sim),
            button_is_active(button.action, sim),
        )

    # Population graph
    history = sim.history
    # Predators are few, so we draw them x4 to keep the line readable
    predators_x4 = [count * 4 for count in history.predators]
    most = max([10] + list(history.population) + list(history.food) + predators_x4)
    draw_graph(
        screen, small_font, PANEL_X, 336, CONTENT_WIDTH, 96,
        lines=[
            ("Population", history.population, POPULATION_COLOR),
            ("Food", history.food, FOOD_COLOR),
            ("Predators x4", predators_x4, PREDATOR_COLOR),
        ],
        max_points=MAX_SAMPLES,
        y_max=most,
        note=f"max {most}",
    )

    # Trait graph: how far each trait has moved from its starting value
    changes = {name: history.relative_change(name) for name in TRAIT_COLORS}
    biggest = max([0.1] + [abs(v) for values in changes.values() for v in values])
    draw_graph(
        screen, small_font, PANEL_X, 438, CONTENT_WIDTH, 96,
        lines=[(name, changes[name], TRAIT_COLORS[name]) for name in TRAIT_COLORS],
        max_points=MAX_SAMPLES,
        y_max=biggest,
        y_min=-biggest,
        note=f"+/-{biggest * 100:.0f}%",
    )

    # Trait distributions
    for i, name in enumerate(TRAIT_COLORS):
        draw_histogram(screen, small_font, creatures, name, PANEL_X + i * 91, 542)

    # Keyboard hints
    hints = [
        "Space=pause  R=restart",
        "P=predators  D=disasters",
        "T=trigger disaster  Click=meteor",
        "Left/Right=speed  Up/Down=food",
    ]
    for i, hint in enumerate(hints):
        screen.blit(small_font.render(hint, True, DIM_TEXT), (PANEL_X, 622 + i * 17))


def main():
    pygame.init()

    screen = pygame.display.set_mode((WINDOW_WIDTH, HEIGHT))
    pygame.display.set_caption("EvoLab - Artificial Life Simulator")

    clock = pygame.time.Clock()
    fonts = (
        pygame.font.SysFont("consolas", 16),
        pygame.font.SysFont("consolas", 14),
        pygame.font.SysFont("consolas", 22),
    )

    sim = Simulation(WORLD_WIDTH, HEIGHT)
    buttons = make_buttons()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key in KEY_ACTIONS:
                sim.handle_action(KEY_ACTIONS[event.key])
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if event.pos[0] < WORLD_WIDTH:
                    # Clicking the world drops a meteor right there
                    sim.strike_meteor(*event.pos)
                else:
                    for button in buttons:
                        if button.contains(event.pos):
                            sim.handle_action(button.action)

        sim.update()

        screen.fill(BACKGROUND)
        draw_world(screen, fonts[2], sim)
        draw_panel(screen, fonts, sim, buttons)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()