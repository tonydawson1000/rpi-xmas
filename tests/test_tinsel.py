from threading import Event

import pytest

from rpi_xmas.common.config import Settings
from rpi_xmas.tinsel import LAYOUT, LEVELS, PIXELS, RGBTree, frame
from rpi_xmas.tinsel.__main__ import play, watch_ip
from rpi_xmas.tinsel.controller import TreeController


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


def test_layout_has_a_height_for_every_led():
    assert LAYOUT.pixels == PIXELS
    assert min(LAYOUT.heights) == 0.0 and max(LAYOUT.heights) == 1.0


def test_play_shows_the_controllers_frames_until_stopped_then_switches_off():
    stop = Event()
    shown = []
    controller = TreeController(LAYOUT, Settings(brightness=0.2, interval=0.001, pattern="rainbow"))
    with RGBTree(brightness=0.1) as tree:
        original = tree.show

        def show(colours):
            shown.append(colours)
            if len(shown) >= 5:
                stop.set()
            original(colours)

        tree.show = show
        play(tree, controller, stop)
        assert tree.brightness == 0.2  # the controller's brightness, not the tree's starting one
    assert len(shown) == 6
    assert set(shown[-1]) == {(0.0, 0.0, 0.0)}  # closing the tree switches it off


def test_layout_is_the_mapped_tree():
    assert len(LEVELS) == LAYOUT.pixels == PIXELS
    assert LAYOUT.heights[3] == 1.0  # LED 3 is the star, alone at the top
    assert sorted(LAYOUT.heights)[-2] == 0.8  # the top row sits one step below it
    assert min(LAYOUT.heights) == 0.0


def test_watch_ip_flashes_the_ip_on_start_and_whenever_it_changes():
    controller = TreeController(LAYOUT, Settings())
    announced, stop = [], Event()
    controller.announce = lambda steps: announced.append(steps)
    ips = ["192.168.1.161", "192.168.1.161", None, "192.168.1.161", "192.168.43.7"]

    def get_ip():
        if len(ips) == 1:
            stop.set()
        return ips.pop(0)

    watch_ip(controller, stop, get_ip=get_ip, every=0)
    # Flashed at start; not for the same IP again, even after a blip; then for the hotspot's new IP.
    assert len(announced) == 2
    assert all(len(colours) == PIXELS for colours, _ in announced[0])
