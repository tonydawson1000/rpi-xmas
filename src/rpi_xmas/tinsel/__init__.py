"""The RGB 3D Xmas tree: 25 APA102-style addressable LEDs, daisy-chained on software SPI."""

from collections.abc import Sequence

from gpiozero import SPIDevice

from rpi_xmas.patterns import Layout

PIXELS = 25
# Pi Hut 3D RGB Xmas Tree: data on GPIO12, clock on GPIO25. Bit-banged, so SPI can stay off.
MOSI_PIN = 12
CLOCK_PIN = 25

RGB = tuple[float, float, float]

# How high each LED sits (1 = bottom row, 9 = star), by position on the chain. Recorded on the real
# tree with tinsel_map.py (PROVISIONAL until mapped); rainbow and aurora move colours by it.
LEVELS: tuple[int, ...] = (
    1, 2, 3, 9, 4, 5, 6, 7, 8, 1, 2, 3, 4, 5, 6, 7, 8, 1, 2, 3, 4, 5, 6, 7, 8,
)  # fmt: skip
LAYOUT = Layout.from_levels(LEVELS)


def frame(colours: Sequence[RGB], brightness: float) -> list[int]:
    """The bytes for one update: a start frame, one 4-byte word per LED, then an end frame.

    Each LED word is 0b111 + 5 bits of global brightness, then blue, green, red (0-255).
    """
    if not 0.0 <= brightness <= 1.0:
        raise ValueError(f"brightness must be between 0 and 1, got {brightness}")
    level = 0b11100000 | round(brightness * 31)
    data = [0, 0, 0, 0]
    for r, g, b in colours:
        data += [level, round(b * 255), round(g * 255), round(r * 255)]
    return data + [0] * 5


class RGBTree(SPIDevice):
    """Set every LED at once with `show([(r, g, b), ...])`, each channel 0-1."""

    def __init__(self, brightness: float = 0.5, pixels: int = PIXELS):
        super().__init__(mosi_pin=MOSI_PIN, clock_pin=CLOCK_PIN)
        self.pixels = pixels
        self.brightness = brightness
        self.colours: list[RGB] = [(0.0, 0.0, 0.0)] * pixels
        self.off()

    def show(self, colours: Sequence[RGB]) -> None:
        if len(colours) != self.pixels:
            raise ValueError(f"expected {self.pixels} colours, got {len(colours)}")
        self._spi.transfer(frame(colours, self.brightness))
        self.colours = list(colours)

    def off(self) -> None:
        self.show([(0.0, 0.0, 0.0)] * self.pixels)

    def close(self) -> None:
        if not self.closed:
            self.off()
        super().close()
