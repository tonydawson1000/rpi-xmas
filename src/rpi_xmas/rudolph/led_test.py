"""Check rudolph's LEDs one at a time, in the order of the numbers printed on the tree.

Keys: SPACE = it lit, f = it did not, b = back one, q = quit. Run it with `make led-test`,
which pauses the rudolph service while the test holds the GPIO pins.
"""

import sys
import termios
import tty
from collections.abc import Callable

from rpi_xmas.rudolph import LABEL_PINS, LED_PINS, make_tree

KEYS = "SPACE = lit, f = not lit, b = back, q = quit"


def getkey() -> str:
    """Read one key press without waiting for Enter."""
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        return sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def check_leds(tree, getkey: Callable[[], str], out: Callable[..., None] = print) -> dict:
    """Light each LED alone and record the answer. Returns {label: lit?} for the LEDs answered."""
    by_pin = dict(zip(LED_PINS, tree, strict=True))
    labels = list(LABEL_PINS)
    results: dict[str | int, bool] = {}
    i = 0
    while i < len(labels):
        label = labels[i]
        pin = LABEL_PINS[label]
        tree.off()
        by_pin[pin].on()
        out(f"LED {label!s:>4}  (GPIO {pin:>2})  lit? ", end="", flush=True)
        key = getkey().lower()
        if key == " ":
            results[label] = True
            out("ok")
            i += 1
        elif key == "f":
            results[label] = False
            out("FAIL")
            i += 1
        elif key == "b":
            out("back")
            i = max(0, i - 1)
        elif key in ("q", "\x03"):
            out("quit")
            break
        else:
            out(f"({KEYS})")
    tree.off()
    return results


def summary(results: dict) -> str:
    failed = [label for label, lit in results.items() if not lit]
    text = f"Tested {len(results)} of {len(LABEL_PINS)} LEDs. "
    if not failed:
        return text + "None failed."
    return text + "Not lit: " + ", ".join(f"LED {lb} (GPIO {LABEL_PINS[lb]})" for lb in failed)


def main() -> None:
    print(f"{len(LABEL_PINS)} LEDs, in the order printed on the tree. {KEYS}\n")
    with make_tree() as tree:
        results = check_leds(tree, getkey)
    print("\n" + summary(results))


if __name__ == "__main__":
    main()
