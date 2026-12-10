"""The pattern library: light shows that work on any tree.

A pattern only does maths: each `next_frame()` returns one (r, g, b) colour per LED, 0-1 each.
It never touches hardware, so every pattern is tested on plain lists.
A tree shows the frames.

    pattern = make_pattern("rainbow", layout)
    tree.show(pattern.next_frame())   # once per frame

Add a pattern: write a `Pattern` subclass in its own module and add it to `PATTERNS`.
"""

from rpi_xmas.patterns.aurora import Aurora
from rpi_xmas.patterns.base import Colour, Layout, Pattern
from rpi_xmas.patterns.rainbow import RainbowSweep
from rpi_xmas.patterns.twinkle import Twinkle

PATTERNS: dict[str, type[Pattern]] = {
    "twinkle": Twinkle,
    "rainbow": RainbowSweep,
    "aurora": Aurora,
}


def make_pattern(name: str, layout: Layout) -> Pattern:
    """A new pattern by name, e.g. from XMAS_PATTERN."""
    try:
        return PATTERNS[name](layout)
    except KeyError:
        raise ValueError(f"unknown pattern {name!r}: choose from {', '.join(PATTERNS)}") from None


__all__ = ["PATTERNS", "Colour", "Layout", "Pattern", "make_pattern"]
