"""Aurora: slow waves of green, teal and violet drift up the tree, like the northern lights."""

import math

from rpi_xmas.patterns.base import Colour, Layout, Pattern, blend

GREEN: Colour = (0.0, 1.0, 0.35)
TEAL: Colour = (0.0, 0.6, 0.8)
VIOLET: Colour = (0.5, 0.0, 1.0)


def wave(x: float) -> float:
    """A smooth 0-1 wave."""
    return 0.5 + 0.5 * math.sin(x)


class Aurora(Pattern):
    def __init__(self, layout: Layout, rng=None):
        super().__init__(layout, rng)
        self.frame = 0
        # Each LED gets a random offset, so the curtain shimmers instead of moving as one block.
        self.offset = [self.rng.uniform(0, 2 * math.pi) for _ in range(layout.pixels)]

    def next_frame(self) -> list[Colour]:
        self.frame += 1
        t = self.frame / 10  # seconds at the default 0.1 s interval
        colours = []
        for height, offset in zip(self.layout.heights, self.offset, strict=True):
            hue = wave(height * 3 - t * 0.4)  # 0 = green, 1 = violet, drifting upwards
            colour = blend(GREEN, TEAL, hue * 2) if hue < 0.5 else blend(TEAL, VIOLET, hue * 2 - 1)
            glow = 0.25 + 0.75 * wave(t * 0.7 + offset) * wave(height * 2 - t * 0.3)
            colours.append((colour[0] * glow, colour[1] * glow, colour[2] * glow))
        return colours
