import random
from itertools import pairwise

import pytest

from rpi_xmas.patterns import FLASHING, GROUPS, PATTERNS, STYLES, Layout, make_pattern
from rpi_xmas.patterns.base import OFF, blend
from rpi_xmas.patterns.disco import Disco
from rpi_xmas.patterns.solid import Solid
from rpi_xmas.patterns.twinkle import PALETTE, Twinkle, shades_of

RED, GREEN, BLUE = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)
SOLIDS = {"red", "green", "blue"}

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
    assert set(PATTERNS) == {
        "twinkle", "rainbow", "aurora",
        "twinkle-rainbow", "twinkle-aurora",
        "twinkle-red", "twinkle-green", "twinkle-blue",
        "red", "green", "blue",
        "disco",
    }  # fmt: skip
    assert isinstance(make_pattern("twinkle", LAYOUT), Twinkle)
    with pytest.raises(ValueError, match="choose from twinkle, rainbow, aurora"):
        make_pattern("techno", LAYOUT)


def test_groups_and_styles_hold_every_pattern_once_for_the_phone_page():
    names = [name for _, members in GROUPS for name in members]
    # A styled pattern has one button; its twinkle version is reached with the solid/twinkle switch.
    names += [styles["twinkle"] for styles in STYLES.values()]
    assert sorted(names) == sorted(PATTERNS)
    assert [title for title, _ in GROUPS] == [
        "Patterns",
        "Twinkle in one colour",
        "Solid colour",
        "Disco (flashing lights)",
    ]


def test_only_disco_is_marked_as_flashing():
    assert {"disco"} == FLASHING


@pytest.mark.parametrize("name", list(PATTERNS))
def test_every_pattern_gives_valid_frames(name):
    shown = frames(PATTERNS[name](LAYOUT, random.Random(1)), 300)
    for frame in shown:
        assert len(frame) == LAYOUT.pixels
        assert all(0.0 <= channel <= 1.0 for colour in frame for channel in colour)


@pytest.mark.parametrize("name", sorted(set(PATTERNS) - FLASHING))
def test_every_pattern_but_disco_is_calm(name):
    shown = frames(PATTERNS[name](LAYOUT, random.Random(1)), 300)
    assert biggest_step(shown) <= 0.15  # calm: nothing flashes from one frame to the next


@pytest.mark.parametrize("name", sorted(set(PATTERNS) - SOLIDS))
def test_every_animated_pattern_moves(name):
    shown = frames(PATTERNS[name](LAYOUT, random.Random(1)), 300)
    assert shown[0] != shown[-1]


@pytest.mark.parametrize(("name", "colour"), [("red", RED), ("green", GREEN), ("blue", BLUE)])
def test_solid_colours_light_every_led_the_same_and_stay_still(name, colour):
    pattern = make_pattern(name, LAYOUT)
    assert isinstance(pattern, Solid)
    for frame in frames(pattern, 5):
        assert frame == [colour] * LAYOUT.pixels


def test_shades_of_a_colour_are_dimmer_copies_of_it():
    assert shades_of(RED) == ((1.0, 0.0, 0.0), (0.5, 0.0, 0.0), (0.2, 0.0, 0.0))


@pytest.mark.parametrize(
    ("name", "channel"), [("twinkle-red", 0), ("twinkle-green", 1), ("twinkle-blue", 2)]
)
def test_one_colour_twinkles_keep_to_that_colour(name, channel):
    pattern = make_pattern(name, LAYOUT)
    lit = set()
    for frame in frames(pattern, 300):
        for colour in frame:
            others = [value for i, value in enumerate(colour) if i != channel]
            assert others == [0.0, 0.0]  # only the one colour, so pure RGB
            lit.add(round(colour[channel], 2))
    assert len(lit) > 3  # it still twinkles: many shades, fading in and out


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


def test_rainbow_and_aurora_come_in_solid_and_twinkle():
    assert STYLES == {
        "rainbow": {"solid": "rainbow", "twinkle": "twinkle-rainbow"},
        "aurora": {"solid": "aurora", "twinkle": "twinkle-aurora"},
    }


@pytest.mark.parametrize("name", list(STYLES))
def test_solid_style_lights_leds_at_the_same_height_alike_and_never_dark(name):
    for frame in frames(make_pattern(STYLES[name]["solid"], LAYOUT), 300):
        assert frame[0] == frame[1]  # same height, same colour: no LED sparkles on its own
        assert all(max(colour) > 0.1 for colour in frame)


@pytest.mark.parametrize("name", list(STYLES))
def test_twinkle_style_fades_each_led_of_the_solid_style_on_its_own(name):
    solid = frames(PATTERNS[STYLES[name]["solid"]](LAYOUT, random.Random(1)), 300)
    twinkling = frames(PATTERNS[STYLES[name]["twinkle"]](LAYOUT, random.Random(1)), 300)
    levels = set()
    for full, faded in zip(solid, twinkling, strict=True):
        for a, b in zip(full, faded, strict=True):
            level = max(b) / max(a)
            assert b == pytest.approx([channel * level for channel in a])  # same colour, dimmer
            levels.add(round(level, 1))
    assert levels == {n / 10 for n in range(11)}  # all the way from dark to full
    assert any(frame[0] != frame[1] for frame in twinkling)  # LEDs don't move in step


def test_disco_is_bonkers():
    pattern = make_pattern("disco", LAYOUT)
    assert isinstance(pattern, Disco)
    shown = frames(pattern, 100)
    assert biggest_step(shown) > 0.8  # LEDs jump straight between colours: it flashes
    changed = [
        sum(a != b for a, b in zip(before, now, strict=True)) for before, now in pairwise(shown)
    ]
    assert min(changed) >= 1  # something changes on every single frame
    colours = {colour for frame in shown for colour in frame}
    assert len(colours) > 50  # random colours at random brightness
    assert OFF in colours  # and LEDs blink off too
