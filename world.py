"""The game rules. No drawing in here, so it can be tested without a window."""

import random

WIDTH = 400
HEIGHT = 600
GROUND = 560

GRAVITY = 0.45
FLAP = -7.2
MAX_FALL = 9

BIRD_X = 100
BIRD_R = 15

ROCK_W = 64
SPACING = 220  # distance between one pair of rocks and the next
START_GAP = 175
MIN_GAP = 130


class Rock:
    def __init__(self, x, gap_y, gap):
        self.x = x
        self.top = gap_y - gap / 2  # bottom end of the upper rock
        self.bottom = gap_y + gap / 2  # top end of the lower rock
        self.passed = False

    def hits(self, x, y, r):
        # closest point of each rock to the bird, then check the distance
        nearest_x = min(max(x, self.x), self.x + ROCK_W)
        for nearest_y in (min(y, self.top), max(y, self.bottom)):
            if (x - nearest_x) ** 2 + (y - nearest_y) ** 2 < r * r:
                return True
        return False


class World:
    def __init__(self, rng=None):
        self.rng = rng or random.Random()
        self.reset()

    def reset(self):
        self.y = HEIGHT / 2
        self.speed = 0
        self.score = 0
        self.rocks = []
        self.started = False
        self.dead = False

    def flap(self):
        if self.dead:
            return
        self.started = True
        self.speed = FLAP

    @property
    def scroll_speed(self):
        # gets a bit faster as you go, but stays playable
        return min(3 + self.score * 0.05, 5)

    def add_rock(self, x):
        gap = max(START_GAP - self.score * 2, MIN_GAP)
        gap_y = self.rng.randint(150, GROUND - 150)
        self.rocks.append(Rock(x, gap_y, gap))

    def step(self):
        """Move the game forward by one frame."""
        if not self.started or self.dead:
            return

        self.speed = min(self.speed + GRAVITY, MAX_FALL)
        self.y += self.speed

        # the ceiling just stops you, it doesn't kill
        if self.y < BIRD_R:
            self.y = BIRD_R
            self.speed = 0

        if not self.rocks or self.rocks[-1].x < WIDTH - SPACING:
            self.add_rock(WIDTH)

        for rock in self.rocks:
            rock.x -= self.scroll_speed
            if not rock.passed and rock.x + ROCK_W < BIRD_X:
                rock.passed = True
                self.score += 1

        self.rocks = [r for r in self.rocks if r.x + ROCK_W > 0]

        if self.y + BIRD_R >= GROUND:
            self.y = GROUND - BIRD_R
            self.dead = True
        elif any(r.hits(BIRD_X, self.y, BIRD_R) for r in self.rocks):
            self.dead = True
