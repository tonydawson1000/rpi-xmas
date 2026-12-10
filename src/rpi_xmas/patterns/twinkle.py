"""Twinkle: each LED slowly fades to a new festive colour, now and then resting dark."""

from rpi_xmas.patterns.base import OFF, Colour, Layout, Pattern, blend

PALETTE: tuple[Colour, ...] = (
    (1.0, 0.0, 0.0),  # red
    (0.0, 0.8, 0.1),  # green
    (1.0, 0.55, 0.0),  # gold
    (0.0, 0.2, 1.0),  # blue
    (0.6, 0.0, 1.0),  # purple
    (1.0, 0.1, 0.4),  # pink
    (1.0, 0.85, 0.6),  # warm white
)
# Each fade takes this many frames: 2-4 s at the default 0.1 s interval.
FADE_STEPS = (20, 40)
DARK_CHANCE = 0.15  # how often an LED rests dark instead of picking a colour


class Twinkle(Pattern):
    def __init__(self, layout: Layout, rng=None):
        super().__init__(layout, rng)
        pixels = layout.pixels
        self.start: list[Colour] = [OFF] * pixels
        self.target: list[Colour] = [self._pick() for _ in range(pixels)]
        self.steps: list[int] = [self.rng.randint(*FADE_STEPS) for _ in range(pixels)]
        # Stagger the start: each LED waits, then fades in from dark, so they never move in step.
        self.done: list[int] = [-self.rng.randrange(s) for s in self.steps]

    def _pick(self) -> Colour:
        return OFF if self.rng.random() < DARK_CHANCE else self.rng.choice(PALETTE)

    def next_frame(self) -> list[Colour]:
        colours = []
        for i in range(self.layout.pixels):
            self.done[i] += 1
            colours.append(
                blend(self.start[i], self.target[i], max(0, self.done[i]) / self.steps[i])
            )
            if self.done[i] >= self.steps[i]:  # arrived: pick the next colour
                self.start[i] = self.target[i]
                self.target[i] = self._pick()
                self.steps[i] = self.rng.randint(*FADE_STEPS)
                self.done[i] = 0
        return colours
