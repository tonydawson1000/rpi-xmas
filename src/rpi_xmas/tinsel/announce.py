"""Flash the last number of tinsel's IP address on the tree, for when it's on a strange network.

How to read it: one white flash says "here it comes". Then each digit in turn: count the green
blinks (3 blinks = 3), and one long red flash means 0. A longer dark gap separates the digits.
So on 192.168.43.123 you'd see: white, 1 green, 2 green, 3 green. Type http://192.168.43.123:5000.

Every blink is slower than 2 a second, well clear of the flash rates that trouble photosensitive
epilepsy (3 or more a second).
"""

from rpi_xmas.patterns.base import OFF, Colour

WHITE: Colour = (1.0, 1.0, 1.0)
GREEN: Colour = (0.0, 1.0, 0.0)
RED: Colour = (1.0, 0.0, 0.0)

Step = tuple[list[Colour], float]  # every LED's colour, and how many seconds to show it


def ip_steps(ip: str, pixels: int) -> list[Step]:
    """The frames that flash the last number of `ip`, e.g. "123" from "192.168.43.123"."""

    def all_leds(colour: Colour, seconds: float) -> Step:
        return [colour] * pixels, seconds

    steps = [all_leds(WHITE, 1.0), all_leds(OFF, 1.0)]
    for digit in ip.rsplit(".", 1)[-1]:
        if digit == "0":
            steps += [all_leds(RED, 1.2), all_leds(OFF, 0.4)]
        else:
            for _ in range(int(digit)):
                steps += [all_leds(GREEN, 0.35), all_leds(OFF, 0.35)]
        steps.append(all_leds(OFF, 1.2))  # gap between digits
    return steps
