"""The red 3D Xmas tree: one LED per GPIO pin."""

from gpiozero import LEDBoard

# Pi Hut 3D Xmas Tree: the star is on GPIO2, the other 24 LEDs on GPIO4-27 (GPIO3 is unused).
STAR_PIN = 2
LED_PINS = (STAR_PIN, *range(4, 28))

# The number printed beside each LED on the tree -> its GPIO pin (from the 2017 xmas-tree repo).
LABEL_PINS: dict[str | int, int] = {
    "star": STAR_PIN,
    1: 4, 2: 15, 3: 13, 4: 21, 5: 25, 6: 8, 7: 5, 8: 10,
    9: 16, 10: 17, 11: 27, 12: 26, 13: 24, 14: 9, 15: 12, 16: 6,
    17: 20, 18: 19, 19: 14, 20: 18, 21: 11, 22: 7, 23: 23, 24: 22,
}  # fmt: skip


def make_tree() -> LEDBoard:
    """All 25 LEDs, dimmable (software PWM)."""
    return LEDBoard(*LED_PINS, pwm=True)
