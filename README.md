# EvoLab 🧬

An artificial life simulator where creatures evolve through natural selection.

Nobody tells the creatures what to become. They only have simple rules: find food, spend energy, reproduce, and pass on slightly mutated genes. Evolution happens on its own.

<!-- After you save a screenshot to docs/screenshot.png, uncomment this line:
![EvoLab screenshot](docs/screenshot.png)
-->

## How it works

Each creature has three genes:

| Gene | What it does | Cost |
|---|---|---|
| **Speed** | How fast the creature moves | Energy use grows with the square of speed |
| **Vision** | How far away it can see food | Wider vision uses a little more energy |
| **Efficiency** | How well it conserves energy | Divides the total energy cost, so higher is better |

Every step, a creature:

1. Spends energy, based on its genes.
2. Heads toward the nearest food it can see, or wanders if it sees none.
3. Eats food it touches to regain energy.
4. Reproduces if it has enough energy. The parent pays an energy cost, and the child inherits its genes with a small random mutation (up to ±10%).
5. Dies when its energy reaches zero.

Food spawns faster in **plentiful** seasons and slower in **scarce** seasons, and the seasons alternate every 20 seconds. In scarce seasons, creatures that waste energy starve first, so over many generations the population drifts toward traits that survive.

## Features

- Creatures with heritable, mutating genes and a generation counter
- Alternating food seasons that create selection pressure
- Live dashboard with population and food graphs
- Trait graph showing how far each gene has moved from its starting value
- Histograms of how each trait is spread across the population
- Pause, simulation speed (1x to 8x) and food supply controls

## Getting started

You need Python 3.10 or newer.

```powershell
git clone https://github.com/AnushaH22/evolab.git
cd evolab

py -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install pygame-ce pytest
python main.py
```

On macOS or Linux, activate the environment with `source .venv/bin/activate` instead.

This project uses [pygame-ce](https://pyga.me/), the community edition of Pygame. It installs as `pygame-ce`, but you still `import pygame` in code.

## Controls

| Action | Button | Key |
|---|---|---|
| Pause / resume | Pause | `Space` |
| Slower / faster simulation | Slower / Faster | `Left` / `Right` |
| Less / more food | Food - / Food + | `Down` / `Up` |
| Restart | Restart | `R` |

## Running the tests

```powershell
python -m pytest
```

## Project structure

```text
evolab/
├── main.py              # Window, drawing and input
├── src/
│   ├── simulation.py    # The world: creatures, food, seasons, controls
│   ├── creature.py      # Movement, energy, eating, reproduction
│   ├── genes.py         # Genes and mutation
│   ├── food.py          # Food items
│   ├── environment.py   # Plentiful and scarce seasons
│   ├── history.py       # Data recorded for the graphs
│   ├── stats.py         # Averages and histogram buckets
│   └── ui.py            # Buttons, graphs and histograms
└── tests/               # Automated tests
```

The simulation logic (`src/`) is kept separate from drawing (`main.py`, `src/ui.py`), so most of it can be tested without opening a window.

## Roadmap

- [x] Moving creatures
- [x] Food, energy and death
- [x] Genes, mutation and reproduction
- [x] Seasons and natural selection
- [x] Dashboard with graphs and controls
- [ ] Predators and prey
- [ ] Environmental disasters
- [ ] Save and load simulations
- [ ] Automated experiments

## License

Released under the [MIT License](LICENSE).

