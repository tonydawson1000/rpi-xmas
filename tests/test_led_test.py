from rpi_xmas.rudolph import LABEL_PINS, light, make_tree
from rpi_xmas.rudolph.led_test import check_leds, summary


def keys(*presses):
    it = iter(presses)
    return lambda: next(it)


def quiet(*_args, **_kwargs):
    pass


def test_walks_the_labels_star_first():
    assert list(LABEL_PINS)[:2] == ["star", 1]


def test_lights_only_the_led_under_test():
    seen = []
    with make_tree() as tree:

        def press():
            seen.append({label: light(tree, label).value for label in LABEL_PINS})
            return "q" if len(seen) == 2 else " "

        check_leds(tree, press, quiet)
        assert all(led.value == 0 for led in tree.leds)
    assert seen[0]["star"] == 1 and sum(seen[0].values()) == 1
    assert seen[1][1] == 1 and sum(seen[1].values()) == 1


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
