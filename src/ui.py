import pygame

from src.genes import GENE_LIMITS
from src.stats import histogram

# Colors used by the dashboard
TEXT_COLOR = (220, 225, 235)
DIM_TEXT = (140, 150, 165)
PANEL_COLOR = (28, 34, 46)
GRAPH_COLOR = (20, 25, 35)
GRID_COLOR = (50, 58, 74)
BUTTON_COLOR = (45, 55, 75)
BUTTON_ACTIVE = (70, 100, 150)
BAR_COLOR = (80, 160, 255)


class Button:
    def __init__(self, action, x, y, width, height):
        self.action = action
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def contains(self, position):
        px, py = position
        return (
            self.x <= px < self.x + self.width
            and self.y <= py < self.y + self.height
        )

    def draw(self, screen, font, label, active=False):
        color = BUTTON_ACTIVE if active else BUTTON_COLOR
        pygame.draw.rect(screen, color, (self.x, self.y, self.width, self.height))
        text_width, text_height = font.size(label)
        text_x = self.x + (self.width - text_width) // 2
        text_y = self.y + (self.height - text_height) // 2
        screen.blit(font.render(label, True, TEXT_COLOR), (text_x, text_y))


def draw_graph(screen, font, x, y, width, height, lines, max_points, y_max, y_min=0.0, note=None):
    """Draw a line graph.

    lines is a list of (label, values, color). Values are plotted from
    the left edge, so the graph fills up and then scrolls.
    """
    # Title row: each label is drawn in its line's color
    label_x = x
    for label, _values, color in lines:
        screen.blit(font.render(label, True, color), (label_x, y))
        label_x += font.size(label)[0] + 12

    # Plot area
    plot_top = y + 20
    plot_height = height - 20
    pygame.draw.rect(screen, GRAPH_COLOR, (x, plot_top, width, plot_height))
    pygame.draw.line(screen, GRID_COLOR, (x, plot_top + plot_height - 1),
                     (x + width - 1, plot_top + plot_height - 1))

    y_range = max(y_max - y_min, 1e-9)

    # A faint zero line when the graph goes below zero
    if y_min < 0 < y_max:
        zero_y = plot_top + plot_height - 2 - int((0 - y_min) / y_range * (plot_height - 4))
        pygame.draw.line(screen, GRID_COLOR, (x, zero_y), (x + width - 1, zero_y))

    step = (width - 1) / (max_points - 1)
    for _label, values, color in lines:
        points = []
        for i, value in enumerate(values):
            fraction = max(0.0, min(1.0, (value - y_min) / y_range))
            px = x + int(i * step)
            py = plot_top + plot_height - 2 - int(fraction * (plot_height - 4))
            points.append((px, py))
        if len(points) >= 2:
            pygame.draw.lines(screen, color, False, points, 2)

    if note:
        screen.blit(font.render(note, True, DIM_TEXT),
                    (x + width - font.size(note)[0] - 4, plot_top + 2))


def draw_histogram(screen, font, creatures, gene_name, x, y, width=88, height=50, bins=10):
    low, high = GENE_LIMITS[gene_name]
    values = [getattr(c.genes, gene_name) for c in creatures]
    counts = histogram(values, low, high, bins)
    tallest = max(counts)

    pygame.draw.rect(screen, GRAPH_COLOR, (x, y, width, height + 22))
    screen.blit(font.render(gene_name, True, TEXT_COLOR), (x + 3, y + 2))

    bar_width = width // bins
    if tallest == 0:
        return
    for i, count in enumerate(counts):
        bar_height = int(height * count / tallest)
        bar_x = x + i * bar_width
        bar_y = y + 22 + (height - bar_height)
        pygame.draw.rect(screen, BAR_COLOR, (bar_x + 1, bar_y, bar_width - 2, bar_height))
        
        