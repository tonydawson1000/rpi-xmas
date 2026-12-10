"""The red 3D Xmas tree: one LED per GPIO pin.

The tree is a nested gpiozero LEDBoard, so code can say what it means:

    tree.star            # the white star (GPIO2)
    tree.lights          # the 24 red LEDs, in the order of the numbers printed on the tree
    light(tree, 7)       # the LED printed "7"
    row(tree, "top")     # the LEDs in the top row
"""

from gpiozero import LED, LEDBoard

STAR_PIN = 2

# The number printed beside each red LED -> its GPIO pin (from the 2017 repo; GPIO3 is unused).
LIGHT_PINS: dict[int, int] = {
    1: 4, 2: 15, 3: 13, 4: 21, 5: 25, 6: 8, 7: 5, 8: 10,
    9: 16, 10: 17, 11: 27, 12: 26, 13: 24, 14: 9, 15: 12, 16: 6,
    17: 20, 18: 19, 19: 14, 20: 18, 21: 11, 22: 7, 23: 23, 24: 22,
}  # fmt: skip

# Every LED by its printed label, star first: what `make led-test` walks through.
LABEL_PINS: dict[str | int, int] = {"star": STAR_PIN, **LIGHT_PINS}

# Rows of LEDs by printed label, from the 2017 downup.py (star, then top, middle and bottom).
ROWS: dict[str, tuple[int, ...]] = {
    "top": (5, 9, 10, 11, 18, 21),
    "middle": (1, 3, 6, 7, 12, 14, 20),
    "bottom": (2, 4, 8, 13, 15, 16, 17, 19, 22, 23, 24),
}

# The order the 2017 cascade.py switched the LEDs on, by printed label.
CASCADE: tuple[int, ...] = (
    18, 5, 9, 11, 21, 10, 7, 12, 6, 1, 14, 3, 20, 24, 13, 15, 2, 17, 16, 23, 8, 22, 4, 19,
)  # fmt: skip


def make_tree() -> LEDBoard:
    """All 25 LEDs, dimmable (software PWM): `tree.star` and `tree.lights` (LED 1 first)."""
    lights = LEDBoard(*(LIGHT_PINS[label] for label in sorted(LIGHT_PINS)), pwm=True)
    return LEDBoard(star=STAR_PIN, lights=lights, pwm=True, _order=("star", "lights"))


def light(tree: LEDBoard, label: str | int) -> LED:
    """The LED with this printed label: "star" or 1-24."""
    return tree.star if label == "star" else tree.lights[label - 1]


def row(tree: LEDBoard, name: str) -> list[LED]:
    """The LEDs in a row: "top", "middle" or "bottom"."""
    return [light(tree, label) for label in ROWS[name]]
