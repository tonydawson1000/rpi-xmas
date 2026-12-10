import random
from itertools import pairwise

import pytest

from rpi_xmas.patterns import PATTERNS, Layout, make_pattern
from rpi_xmas.patterns.base import OFF, blend
from rpi_xmas.patterns.twinkle import PALETTE, Twinkle

# A small made-up tree: 5 levels, bottom to top, plus a star.
LAYOUT = Layout.from_levels([1, 1, 2, 2, 3, 3, 4, 4, 5, 9])


def frames(pattern, n):
    return [pattern.next_frame() for _ in range(n)]


def biggest_step(frame_list):
    """The largest change of any channel of any LED between two frames in a row."""
    return max(
        abs(now - before)
        for a, b in pairwise(frame_list)
        for colour_a, colour_b in zip(a, b, strict=True)
        for before, now in zip(colour_a, colour_b, strict=True)
    )


def test_layout_from_levels_scales_to_0_1():
    assert Layout.from_levels([1, 5, 9]).heights == (0.0, 0.5, 1.0)
    assert Layout.from_levels([3, 3]).heights == (0.0, 0.0)  # no divide by zero
    assert LAYOUT.pixels == 10


def test_blend():
    assert blend((0, 0, 0), (1, 0.5, 0), 0.5) == (0.5, 0.25, 0)


def test_make_pattern_by_name():
    assert set(PATTERNS) == {"twinkle", "rainbow", "aurora"}
    assert isinstance(make_pattern("twinkle", LAYOUT), Twinkle)
    with pytest.raises(ValueError, match="choose from twinkle, rainbow, aurora"):
        make_pattern("disco", LAYOUT)


@pytest.mark.parametrize("name", list(PATTERNS))
def test_every_pattern_gives_valid_calm_frames(name):
    pattern = PATTERNS[name](LAYOUT, random.Random(1))
    shown = frames(pattern, 300)
    for frame in shown:
        assert len(frame) == LAYOUT.pixels
        assert all(0.0 <= channel <= 1.0 for colour in frame for channel in colour)
    assert biggest_step(shown) <= 0.15  # calm: nothing flashes from one frame to the next
    assert shown[0] != shown[-1]  # but it does move


def test_twinkle_fades_in_from_dark_between_palette_colours():
    pattern = Twinkle(LAYOUT, random.Random(7))
    shown = [[OFF] * LAYOUT.pixels, *frames(pattern, 300)]
    assert biggest_step(shown) <= 1 / 20 + 1e-9  # one step of the shortest (20-frame) fade
    assert set(pattern.target) <= {*PALETTE, OFF}
    assert len(set(pattern.target)) > 1  # multicoloured


def test_rainbow_colours_climb_the_tree():
    pattern = make_pattern("rainbow", LAYOUT)
    first = pattern.next_frame()
    assert first[0] == first[1]  # LEDs at the same height match
    assert first[0] != first[-1]  # bottom and top differ
    # A colour seen low down now is seen higher up a little later.
    later = frames(pattern, 30)[-1]
    assert (
        min(
            range(len(later)),
            key=lambda i: sum(abs(a - b) for a, b in zip(later[i], first[0], strict=True)),
        )
        > 1
    )


def test_aurora_keeps_to_greens_teals_and_violets():
    for frame in frames(make_pattern("aurora", LAYOUT), 200):
        for red, green, blue in frame:
            assert red <= max(green, blue)  # never mostly red or orange
