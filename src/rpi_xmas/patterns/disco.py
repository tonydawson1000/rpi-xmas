"""Disco: fast, flashy, bonkers. Random LEDs jump to random colours at random brightness.

⚠️ FLASHING LIGHTS. It changes every frame: the remote starts it at full speed (up to 50 times a
second) and full brightness. Flashing faster than 3 times a second can trigger seizures in people
with photosensitive epilepsy, so the phone page asks before starting it. It is listed in `FLASHING`.
"""

import colorsys

from rpi_xmas.patterns.base import OFF, Colour, Layout, Pattern

CHANGE_CHANCE = 0.5  # each frame, about half the LEDs jump to something new
DARK_CHANCE = 0.2  # of those, this many blink off instead
DIMMEST = 0.15  # random brightness runs from this up to full


class Disco(Pattern):
    def __init__(self, layout: Layout, rng=None):
        super().__init__(layout, rng)
        self.colours: list[Colour] = [self._random_colour() for _ in range(layout.pixels)]

    def _random_colour(self) -> Colour:
        if self.rng.random() < DARK_CHANCE:
            return OFF
        hue = self.rng.random()  # any colour of the rainbow, fully saturated
        brightness = self.rng.uniform(DIMMEST, 1.0)
        return colorsys.hsv_to_rgb(hue, 1.0, brightness)

    def next_frame(self) -> list[Colour]:
        for i in range(self.layout.pixels):
            if self.rng.random() < CHANGE_CHANCE:
                self.colours[i] = self._random_colour()
        # Never a still frame: make sure at least one LED jumps.
        i = self.rng.randrange(self.layout.pixels)
        old = self.colours[i]
        while self.colours[i] == old:
            self.colours[i] = self._random_colour()
        return list(self.colours)
