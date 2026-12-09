import random
from threading import Event

from rpi_xmas.common.config import Settings
from rpi_xmas.rudolph import LED_PINS, make_tree
from rpi_xmas.rudolph.__main__ import twinkle


def test_tree_has_25_leds_without_gpio3():
    assert len(LED_PINS) == 25
    assert 3 not in LED_PINS


def test_twinkle_lights_star_and_stops():
    stop = Event()
    settings = Settings(brightness=0.4, interval=0.001)

    class StopAfter(random.Random):
        calls = 0

        def choice(self, seq):
            self.calls += 1
            if self.calls > 20:
                stop.set()
            return super().choice(seq)

    with make_tree() as tree:
        twinkle(tree, settings, stop, StopAfter(1))
        assert tree[0].value == 0.4
