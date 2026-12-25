"""The pattern library: light shows that work on any tree.

A pattern only does maths: each `next_frame()` returns one (r, g, b) colour per LED, 0-1 each.
It never touches hardware, so every pattern is tested on plain lists.
A tree shows the frames.

    pattern = make_pattern("rainbow", layout)
    tree.show(pattern.next_frame())   # once per frame

Add a pattern: write a `Pattern` subclass in its own module, add it to `PATTERNS`, and add its
name to one of the `GROUPS` (the sections on the phone page). To give it a solid/twinkle switch,
add a `Twinkling` version and list the pair in `STYLES`.
"""

from collections.abc import Callable
from functools import partial

from rpi_xmas.patterns.aurora import Aurora
from rpi_xmas.patterns.base import Colour, Layout, Pattern
from rpi_xmas.patterns.disco import Disco
from rpi_xmas.patterns.rainbow import RainbowSweep
from rpi_xmas.patterns.solid import Solid
from rpi_xmas.patterns.twinkle import Twinkle, shades_of
from rpi_xmas.patterns.twinkling import Twinkling

RED: Colour = (1.0, 0.0, 0.0)
GREEN: Colour = (0.0, 1.0, 0.0)
BLUE: Colour = (0.0, 0.0, 1.0)

# Name -> how to build it from (layout, rng). `partial` fixes some constructor arguments up front,
# like a lambda that captures them, so one class can serve several names.
PATTERNS: dict[str, Callable[..., Pattern]] = {
    "twinkle": Twinkle,
    "rainbow": RainbowSweep,
    "aurora": Aurora,
    "twinkle-rainbow": partial(Twinkling, inner=RainbowSweep),
    "twinkle-aurora": partial(Twinkling, inner=Aurora),
    "twinkle-red": partial(Twinkle, palette=shades_of(RED)),
    "twinkle-green": partial(Twinkle, palette=shades_of(GREEN)),
    "twinkle-blue": partial(Twinkle, palette=shades_of(BLUE)),
    "red": partial(Solid, colour=RED),
    "green": partial(Solid, colour=GREEN),
    "blue": partial(Solid, colour=BLUE),
    "disco": Disco,
}

# Patterns with a solid/twinkle switch on the phone page: button name -> style -> pattern name.
# Solid keeps every LED lit; twinkle fades each one in and out. Both keep the moving colours.
STYLES: dict[str, dict[str, str]] = {
    "rainbow": {"solid": "rainbow", "twinkle": "twinkle-rainbow"},
    "aurora": {"solid": "aurora", "twinkle": "twinkle-aurora"},
}

# How the phone page lays the patterns out: (section title, pattern names).
# Twinkle versions from STYLES are left out: the switch picks those.
GROUPS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Patterns", ("twinkle", "rainbow", "aurora")),
    ("Twinkle in one colour", ("twinkle-red", "twinkle-green", "twinkle-blue")),
    ("Solid colour", ("red", "green", "blue")),
    ("Disco (flashing lights)", ("disco",)),
)

# Patterns that flash fast. The phone page shows a photosensitive epilepsy warning before these.
FLASHING: frozenset[str] = frozenset({"disco"})


def make_pattern(name: str, layout: Layout) -> Pattern:
    """A new pattern by name, e.g. from XMAS_PATTERN."""
    try:
        return PATTERNS[name](layout)
    except KeyError:
        raise ValueError(f"unknown pattern {name!r}: choose from {', '.join(PATTERNS)}") from None


__all__ = [
    "FLASHING",
    "GROUPS",
    "PATTERNS",
    "STYLES",
    "Colour",
    "Layout",
    "Pattern",
    "make_pattern",
]
