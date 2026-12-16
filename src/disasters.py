import random

# Timing (measured in simulation steps, 60 steps = 1 second)
MIN_GAP = 2400  # at least 40 seconds between automatic disasters
MAX_GAP = 4800  # at most 80 seconds

KINDS = ["meteor", "drought", "cold"]
DURATIONS = {"drought": 720, "cold": 720}  # both last 12 seconds

# Automatic disasters wait until at least this many creatures are alive,
# so a small, struggling population isn't wiped out by bad luck.
MIN_POPULATION = 25

# Meteor settings
METEOR_RADIUS = 120
METEORS_PER_SHOWER = 2
IMPACT_FRAMES = 45  # how long the blast ring stays on screen

# Cold snap: creatures lose this much EXTRA energy, as a multiple of normal.
# 0.5 means they burn energy 1.5 times as fast.
COLD_EXTRA_DRAIN = 0.5


class Impact:
    """A meteor blast. It only exists so we can draw an expanding ring."""

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.frames_left = IMPACT_FRAMES

    @property
    def progress(self):
        """0.0 when the meteor lands, rising to 1.0 as the ring fades."""
        return 1 - self.frames_left / IMPACT_FRAMES


class DisasterState:
    """Tracks which disaster is active and when the next one is due."""

    def __init__(self):
        self.active = None  # "drought", "cold", or None
        self.frames_left = 0
        self.countdown = random.randint(MIN_GAP, MAX_GAP)
        self.impacts = []

    def start(self, kind):
        self.active = kind
        self.frames_left = DURATIONS[kind]

    def stop(self):
        self.active = None
        self.frames_left = 0

    def add_impact(self, x, y):
        self.impacts.append(Impact(x, y))

    @property
    def food_multiplier(self):
        return 0.0 if self.active == "drought" else 1.0

    @property
    def extra_drain(self):
        return COLD_EXTRA_DRAIN if self.active == "cold" else 0.0

    @property
    def seconds_left(self):
        return (self.frames_left + 59) // 60

    def update(self, automatic):
        """Advance one step. Returns True when a new disaster should strike."""
        if self.active:
            self.frames_left -= 1
            if self.frames_left <= 0:
                self.stop()

        for impact in self.impacts:
            impact.frames_left -= 1
        self.impacts = [i for i in self.impacts if i.frames_left > 0]

        # The countdown only runs when automatic disasters are on
        # and nothing is happening right now.
        if not automatic or self.active:
            return False

        self.countdown -= 1
        if self.countdown <= 0:
            self.countdown = random.randint(MIN_GAP, MAX_GAP)
            return True
        return False
    
    