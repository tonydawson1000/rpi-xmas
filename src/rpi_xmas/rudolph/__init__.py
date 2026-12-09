"""The red 3D Xmas tree: one LED per GPIO pin."""

from gpiozero import LEDBoard

# Pi Hut 3D Xmas Tree: the star is on GPIO2, the other 24 LEDs on GPIO4-27 (GPIO3 is unused).
STAR_PIN = 2
LED_PINS = (STAR_PIN, *range(4, 28))


def make_tree() -> LEDBoard:
    """All 25 LEDs, dimmable (software PWM)."""
    return LEDBoard(*LED_PINS, pwm=True)
