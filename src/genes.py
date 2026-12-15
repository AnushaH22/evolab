import random

# Allowed range for each gene: (minimum, maximum)
GENE_LIMITS = {
    "speed": (0.8, 4.0),
    "vision": (20.0, 160.0),
    "efficiency": (0.6, 1.6),
}

# A mutation changes a gene by up to +/- 10%
MUTATION_STRENGTH = 0.10


def clamp(value, low, high):
    return max(low, min(high, value))


class Genes:
    def __init__(self, speed=2.0, vision=80.0, efficiency=1.0):
        self.speed = speed
        self.vision = vision
        self.efficiency = efficiency

    def mutate(self):
        """Return a NEW Genes object with slightly changed values."""
        values = {}
        for name, (low, high) in GENE_LIMITS.items():
            parent_value = getattr(self, name)
            change = random.uniform(-MUTATION_STRENGTH, MUTATION_STRENGTH)
            values[name] = clamp(parent_value * (1 + change), low, high)
        return Genes(**values)
    
    