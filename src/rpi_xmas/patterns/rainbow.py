"""Rainbow sweep: bands of rainbow colour rise slowly from the bottom of the tree to the top."""

import colorsys

from rpi_xmas.patterns.base import Colour, Pattern

SWEEP_FRAMES = 100  # frames for the rainbow to rise one full tree height: 10 s at 0.1 s
# How much of the rainbow fits on the tree at once: under 1, so the star differs from the base.
BANDS = 0.75


class RainbowSweep(Pattern):
    frame = 0

    def next_frame(self) -> list[Colour]:
        self.frame += 1
        shift = self.frame / SWEEP_FRAMES
        # Hue depends on height minus time, so each colour climbs the tree as time goes on.
        return [
            colorsys.hsv_to_rgb((h * BANDS - shift) % 1.0, 1.0, 1.0) for h in self.layout.heights
        ]
