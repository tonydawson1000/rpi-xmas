"""Run tinsel: play the pattern named by XMAS_PATTERN (twinkle, rainbow or aurora) until stopped."""

import contextlib
import signal
from threading import Event

from rpi_xmas.common.config import Settings
from rpi_xmas.patterns import Pattern, make_pattern
from rpi_xmas.tinsel import LAYOUT, RGBTree


def play(tree: RGBTree, pattern: Pattern, settings: Settings, stop: Event) -> None:
    """Show one frame every XMAS_INTERVAL seconds until `stop` is set."""
    while not stop.is_set():
        tree.show(pattern.next_frame())
        stop.wait(settings.interval)


def main() -> None:
    settings = Settings.from_env()
    pattern = make_pattern(settings.pattern, LAYOUT)  # fails fast on a misspelt XMAS_PATTERN
    stop = Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    with RGBTree(brightness=settings.brightness) as tree, contextlib.suppress(KeyboardInterrupt):
        play(tree, pattern, settings, stop)


if __name__ == "__main__":
    main()
