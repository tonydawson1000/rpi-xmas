"""Solid: every LED shows one colour and stays still."""

from rpi_xmas.patterns.base import Colour, Layout, Pattern


class Solid(Pattern):
    def __init__(self, layout: Layout, rng=None, *, colour: Colour):
        super().__init__(layout, rng)
        self.colour = colour

    def next_frame(self) -> list[Colour]:
        return [self.colour] * self.layout.pixels
