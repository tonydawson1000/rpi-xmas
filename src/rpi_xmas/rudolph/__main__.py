"""Run rudolph: the star stays lit and the other LEDs twinkle."""

import contextlib
import random
import signal
from threading import Event

from rpi_xmas.common.config import Settings
from rpi_xmas.rudolph import make_tree


def twinkle(tree, settings: Settings, stop: Event, rng: random.Random | None = None) -> None:
    rng = rng or random.Random()
    tree.star.value = settings.brightness
    lights = list(tree.lights)
    while not stop.is_set():
        rng.choice(lights).value = rng.choice((0.0, settings.brightness))
        stop.wait(settings.interval)


def main() -> None:
    settings = Settings.from_env()
    stop = Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    with make_tree() as tree:
        with contextlib.suppress(KeyboardInterrupt):
            twinkle(tree, settings, stop)
        tree.off()


if __name__ == "__main__":
    main()
