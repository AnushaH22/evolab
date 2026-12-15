from src.creature import Creature
from src.genes import GENE_LIMITS, Genes


def test_mutation_stays_within_limits():
    genes = Genes()
    for _ in range(1000):
        genes = genes.mutate()
        for name, (low, high) in GENE_LIMITS.items():
            assert low <= getattr(genes, name) <= high


def test_child_gets_its_own_genes():
    parent = Creature(10, 10, energy=130)
    child = parent.reproduce()
    assert child.genes is not parent.genes


def test_reproduction_costs_energy():
    parent = Creature(10, 10, energy=130)
    parent.reproduce()
    assert parent.energy == 70
    

def test_child_generation_goes_up():
    parent = Creature(10, 10, energy=130)
    child = parent.reproduce()
    assert child.generation == parent.generation + 1
    
    
    