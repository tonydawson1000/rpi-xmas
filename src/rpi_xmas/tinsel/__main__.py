"""Run tinsel: a calm multicoloured twinkle.

Each LED slowly fades to a new festive colour, now and then resting dark for a moment, so the tree
is always gently changing but never flashing.
"""

import contextlib
import random
import signal
from threading import Event

from rpi_xmas.common.config import Settings
from rpi_xmas.tinsel import RGB, RGBTree

PALETTE: tuple[RGB, ...] = (
    (1.0, 0.0, 0.0),  # red
    (0.0, 0.8, 0.1),  # green
    (1.0, 0.55, 0.0),  # gold
    (0.0, 0.2, 1.0),  # blue
    (0.6, 0.0, 1.0),  # purple
    (1.0, 0.1, 0.4),  # pink
    (1.0, 0.85, 0.6),  # warm white
)
DARK: RGB = (0.0, 0.0, 0.0)
# Each fade takes this many frames: 2-4 s at the default 0.1 s interval.
FADE_STEPS = (20, 40)
DARK_CHANCE = 0.15  # how often an LED rests dark instead of picking a colour


def blend(a: RGB, b: RGB, t: float) -> RGB:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


class Twinkle:
    """Per-LED fades: each LED moves to its own target colour over its own number of frames."""

    def __init__(self, pixels: int, rng: random.Random):
        self.rng = rng
        self.start: list[RGB] = [DARK] * pixels
        self.target: list[RGB] = [self._pick() for _ in range(pixels)]
        self.steps: list[int] = [rng.randint(*FADE_STEPS) for _ in range(pixels)]
        # Stagger the start: each LED waits, then fades in from dark, so they never move in step.
        self.done: list[int] = [-rng.randrange(s) for s in self.steps]

    def _pick(self) -> RGB:
        return DARK if self.rng.random() < DARK_CHANCE else self.rng.choice(PALETTE)

    def tick(self) -> list[RGB]:
        """Advance every LED one frame and return the colours to show."""
        colours = []
        for i in range(len(self.target)):
            self.done[i] += 1
            colour = blend(self.start[i], self.target[i], max(0, self.done[i]) / self.steps[i])
            if self.done[i] >= self.steps[i]:
                self.start[i] = self.target[i]
                self.target[i] = self._pick()
                self.steps[i] = self.rng.randint(*FADE_STEPS)
                self.done[i] = 0
            colours.append(colour)
        return colours


def twinkle(
    tree: RGBTree, settings: Settings, stop: Event, rng: random.Random | None = None
) -> None:
    effect = Twinkle(tree.pixels, rng or random.Random())
    while not stop.is_set():
        tree.show(effect.tick())
        stop.wait(settings.interval)


def main() -> None:
    settings = Settings.from_env()
    stop = Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    with RGBTree(brightness=settings.brightness) as tree, contextlib.suppress(KeyboardInterrupt):
        twinkle(tree, settings, stop)


if __name__ == "__main__":
    main()
