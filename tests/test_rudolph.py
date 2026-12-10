import random
from threading import Event

from rpi_xmas.common.config import Settings
from rpi_xmas.rudolph import CASCADE, LABEL_PINS, LIGHT_PINS, ROWS, STAR_PIN, light, make_tree, row
from rpi_xmas.rudolph.__main__ import twinkle


def gpio(led) -> int:
    return int(led.pin.info.name.removeprefix("GPIO"))


def test_25_leds_on_gpio2_and_4_to_27():
    assert sorted(LABEL_PINS.values()) == [2, *range(4, 28)]
    assert LABEL_PINS["star"] == STAR_PIN == 2


def test_rows_and_cascade_cover_every_light_once():
    labels = sorted(LIGHT_PINS)
    assert sorted(label for r in ROWS.values() for label in r) == labels
    assert sorted(CASCADE) == labels


def test_tree_has_named_star_and_lights_in_label_order():
    with make_tree() as tree:
        assert len(tree.leds) == 25
        assert gpio(tree.star) == STAR_PIN
        pins = [gpio(led) for led in tree.lights]
        assert pins == [LIGHT_PINS[label] for label in range(1, 25)]


def test_light_and_row_find_leds_by_printed_label():
    with make_tree() as tree:
        assert light(tree, "star") is tree.star
        assert gpio(light(tree, 18)) == 19  # LED 18 is on GPIO19
        assert [gpio(led) for led in row(tree, "top")] == [
            LIGHT_PINS[label] for label in ROWS["top"]
        ]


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
        assert tree.star.value == 0.4
