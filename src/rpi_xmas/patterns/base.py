"""What every pattern shares: a colour type, a tree layout and the Pattern base class."""

import random
from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass

Colour = tuple[float, float, float]  # (red, green, blue), each 0-1
OFF: Colour = (0.0, 0.0, 0.0)


@dataclass(frozen=True)
class Layout:
    """Where the LEDs are: `heights[i]` is how high LED i sits, from 0.0 (bottom) to 1.0 (top)."""

    heights: tuple[float, ...]

    @classmethod
    def from_levels(cls, levels: Sequence[int]) -> "Layout":
        """From whole-number levels (1 = bottom row, highest = star), as tinsel_map.py records."""
        low, high = min(levels), max(levels)
        span = (high - low) or 1
        return cls(tuple((level - low) / span for level in levels))

    @property
    def pixels(self) -> int:
        return len(self.heights)


def blend(a: Colour, b: Colour, t: float) -> Colour:
    """The colour t of the way from a to b (t = 0 gives a, t = 1 gives b)."""
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


class Pattern(ABC):
    """A light show. Subclasses implement `next_frame()`, called every XMAS_INTERVAL seconds."""

    def __init__(self, layout: Layout, rng: random.Random | None = None):
        self.layout = layout
        self.rng = rng or random.Random()

    @abstractmethod
    def next_frame(self) -> list[Colour]:
        """Advance one frame and return one colour per LED."""
