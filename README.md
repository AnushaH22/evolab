# EvoLab 🧬

An artificial life simulator where creatures evolve through natural selection.

Nobody tells the creatures what to become. They get a few simple rules, such as finding food, spending energy, reproducing with mutations and avoiding predators, and evolution does the rest.

## How it works

- **Creatures** (blue) wander, chase food they can see, and flee from predators.
- **Genes:** every creature has three inherited traits, **speed**, **vision** and **efficiency**. Children inherit them with small random mutations (up to ±10%).
- **Trade-offs:** being fast or far-sighted costs extra energy, and efficiency reduces that cost. No trait is free, so no trait wins automatically.
- **Seasons:** food alternates between plentiful and scarce every 20 seconds, which puts pressure on the population.
- **Predators** (red) hunt creatures when they are hungry, and they stop chasing once they are well fed. If they die out, a few new ones wander in after a while.
- **Disasters** strike now and then, once the population is big enough to survive them:
  - **Meteor shower:** two meteors destroy everything inside their blast radius.
  - **Drought:** half the food disappears and no new food grows for 12 seconds.
  - **Cold snap:** creatures burn energy 1.5 times as fast for 12 seconds.

Creatures that survive long enough to reproduce pass their genes on, so the population's average traits drift over time.

## Run it

You need Python 3 and [pygame-ce](https://pyga.me/).

```bash
git clone https://github.com/AnushaH22/evolab.git
cd evolab
python -m venv .venv
.venv\Scripts\activate          # Windows (PowerShell: .\.venv\Scripts\Activate.ps1)
python -m pip install pygame-ce pytest
python main.py
```

On macOS or Linux, activate the environment with `source .venv/bin/activate` instead.

## Controls

| Key | Button | Action |
|---|---|---|
| Space | Pause / Resume | Pause the simulation |
| ← / → | Slower / Faster | Run at 1×, 2×, 4× or 8× speed |
| ↓ / ↑ | Food − / Food + | Change how much food spawns |
| P | Predators | Turn predators on or off |
| D | Disasters | Turn automatic disasters on or off |
| T | | Trigger a random disaster right now |
| Click the world | | Drop a meteor where you click |
| R | Restart | Start a new world |

The **Disasters** button only controls automatic disasters. `T` and clicking always work.

The panel on the right shows live population and trait graphs, along with a histogram of each trait.

## Project structure

```text
evolab/
├── main.py            # window, drawing and input
├── src/
│   ├── simulation.py  # the world: creatures, food, predators, controls
│   ├── creature.py    # prey behavior, energy and reproduction
│   ├── predator.py    # predator behavior
│   ├── disasters.py   # disaster timing and settings
│   ├── genes.py       # traits and mutation
│   ├── environment.py # seasons
│   ├── history.py     # data recorded for the graphs
│   ├── stats.py       # averages and histograms
│   ├── food.py
│   └── ui.py          # buttons, graphs and histograms
└── tests/
```

## Tests

```bash
python -m pytest
```

## License

MIT. See [LICENSE](LICENSE).


