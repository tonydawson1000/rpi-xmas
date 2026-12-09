from rpi_xmas.rudolph import LABEL_PINS, LED_PINS, make_tree
from rpi_xmas.rudolph.led_test import check_leds, summary


def keys(*presses):
    it = iter(presses)
    return lambda: next(it)


def quiet(*_args, **_kwargs):
    pass


def test_labels_cover_every_led_pin_once():
    assert sorted(LABEL_PINS.values()) == sorted(LED_PINS)
    assert list(LABEL_PINS)[:2] == ["star", 1]


def test_lights_only_the_led_under_test():
    seen = []
    with make_tree() as tree:

        def press():
            seen.append([led.value for led in tree])
            return "q" if len(seen) == 2 else " "

        check_leds(tree, press, quiet)
        assert all(led.value == 0 for led in tree)
    star_index = LED_PINS.index(LABEL_PINS["star"])
    led1_index = LED_PINS.index(LABEL_PINS[1])
    assert seen[0][star_index] == 1 and sum(seen[0]) == 1
    assert seen[1][led1_index] == 1 and sum(seen[1]) == 1


def test_records_fails_back_and_quit():
    with make_tree() as tree:
        results = check_leds(tree, keys(" ", "f", "b", "x", " ", "f", "q"), quiet)
    assert results == {"star": True, 1: True, 2: False}
    assert summary(results) == "Tested 3 of 25 LEDs. Not lit: LED 2 (GPIO 15)"


def test_runs_through_all_25():
    with make_tree() as tree:
        results = check_leds(tree, keys(*[" "] * 25), quiet)
    assert len(results) == 25 and all(results.values())
    assert summary(results) == "Tested 25 of 25 LEDs. None failed."
