# Environment settings (measured in frames, 60 frames = 1 second)
SEASON_LENGTH = 1200  # each season lasts 20 seconds

PLENTIFUL_SPAWN_CHANCE = 0.12
SCARCE_SPAWN_CHANCE = 0.04


class Environment:
    """Alternates between plentiful and scarce food seasons."""

    def __init__(self):
        self.frame = 0

    def update(self):
        self.frame += 1

    @property
    def is_scarce(self):
        return (self.frame // SEASON_LENGTH) % 2 == 1

    @property
    def season_name(self):
        return "Scarce" if self.is_scarce else "Plentiful"

    @property
    def spawn_chance(self):
        return SCARCE_SPAWN_CHANCE if self.is_scarce else PLENTIFUL_SPAWN_CHANCE

    @property
    def seconds_left(self):
        frames_left = SEASON_LENGTH - (self.frame % SEASON_LENGTH)
        return frames_left // 60


