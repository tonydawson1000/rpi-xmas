import random
from threading import Event

import pytest

from rpi_xmas.common.config import Settings
from rpi_xmas.tinsel import PIXELS, RGBTree, frame
from rpi_xmas.tinsel.__main__ import DARK, PALETTE, Twinkle, twinkle


def test_frame_layout():
    data = frame([(1.0, 0.5, 0.0), (0.0, 0.0, 1.0)], brightness=1.0)
    assert data[:4] == [0, 0, 0, 0]  # start frame
    assert data[4:8] == [0xFF, 0, 128, 255]  # full brightness, then blue, green, red
    assert data[8:12] == [0xFF, 255, 0, 0]
    assert data[12:] == [0] * 5  # end frame


def test_frame_brightness_bits_and_range():
    assert frame([(0, 0, 0)], 0.0)[4] == 0b11100000
    assert frame([(0, 0, 0)], 0.5)[4] == 0b11100000 | 16
    with pytest.raises(ValueError):
        frame([(0, 0, 0)], 1.5)


def test_tree_shows_and_switches_off():
    with RGBTree(brightness=0.2) as tree:
        assert tree.pixels == PIXELS
        tree.show([(1.0, 0.0, 0.0)] * PIXELS)
        assert tree.colours[0] == (1.0, 0.0, 0.0)
        with pytest.raises(ValueError):
            tree.show([(0.0, 0.0, 0.0)])
        tree.off()
        assert set(tree.colours) == {(0.0, 0.0, 0.0)}


def test_twinkle_fades_smoothly_between_palette_colours():
    effect = Twinkle(PIXELS, random.Random(7))
    previous = [DARK] * PIXELS  # it starts from dark and fades in
    for _ in range(300):
        colours = effect.tick()
        for before, now in zip(previous, colours, strict=True):
            assert all(0.0 <= c <= 1.0 for c in now)
            # calm: no channel moves more than one step of the shortest (20-frame) fade
            assert all(abs(n - b) <= 1 / 20 + 1e-9 for n, b in zip(now, before, strict=True))
        previous = colours
    assert set(effect.target) <= {*PALETTE, DARK}
    assert len(set(effect.target)) > 1  # multicoloured, not all one colour


def test_twinkle_runs_and_stops():
    stop = Event()
    shown = []
    with RGBTree(brightness=0.1) as tree:
        original = tree.show

        def show(colours):
            shown.append(colours)
            if len(shown) >= 5:
                stop.set()
            original(colours)

        tree.show = show
        twinkle(tree, Settings(brightness=0.1, interval=0.001), stop, random.Random(1))
    assert len(shown) == 6
    assert set(shown[-1]) == {(0.0, 0.0, 0.0)}  # closing the tree switches it off
