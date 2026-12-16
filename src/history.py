from collections import deque

from src.genes import GENE_LIMITS, Genes
from src.stats import average

MAX_SAMPLES = 300  # how many data points the graphs remember


class History:
    """Remembers how the population and its traits change over time."""

    def __init__(self, max_samples=MAX_SAMPLES):
        self.max_samples = max_samples
        self.population = deque(maxlen=max_samples)
        self.food = deque(maxlen=max_samples)
        self.predators = deque(maxlen=max_samples)
        self.traits = {name: deque(maxlen=max_samples) for name in GENE_LIMITS}

    def record(self, creatures, food_count, predator_count=0):
        self.population.append(len(creatures))
        self.food.append(food_count)
        self.predators.append(predator_count)

        for name, values in self.traits.items():
            if creatures:
                values.append(average([getattr(c.genes, name) for c in creatures]))
            elif values:
                # Everyone died, so keep the last known value
                values.append(values[-1])
            else:
                values.append(0.0)

    def relative_change(self, name):
        """Trait averages as a fraction above or below the starting value.

        0.0 means no change, 0.2 means 20% higher than the first generation.
        """
        start = getattr(Genes(), name)
        return [value / start - 1 for value in self.traits[name]]
    
    