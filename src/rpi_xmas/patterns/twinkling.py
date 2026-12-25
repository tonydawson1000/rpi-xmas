"""Twinkling: any other pattern, with each LED fading in and out on its own.

It wraps a pattern (the decorator pattern, as in C#): the inner one still picks every colour, and a
white Twinkle running alongside says how bright each LED is right now.
"""

from collections.abc import Callable

from rpi_xmas.patterns.base import Colour, Layout, Pattern
from rpi_xmas.patterns.twinkle import Twinkle, shades_of

WHITE: Colour = (1.0, 1.0, 1.0)


class Twinkling(Pattern):
    def __init__(self, layout: Layout, rng=None, *, inner: Callable[..., Pattern]):
        super().__init__(layout, rng)
        self.inner = inner(layout, self.rng)
        self.sparkle = Twinkle(layout, self.rng, palette=shades_of(WHITE))

    def next_frame(self) -> list[Colour]:
        colours = self.inner.next_frame()
        # Every shade of white has r == g == b, so any one channel is the LED's level, 0-1.
        levels = [level for level, _, _ in self.sparkle.next_frame()]
        return [
            (r * level, g * level, b * level)
            for (r, g, b), level in zip(colours, levels, strict=True)
        ]
