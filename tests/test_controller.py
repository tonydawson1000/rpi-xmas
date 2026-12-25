"""TreeController: the remote's 'model'. Plain Python, so it's tested without Flask or hardware."""

import pytest

from rpi_xmas.common.config import Settings
from rpi_xmas.patterns import Layout
from rpi_xmas.patterns.aurora import Aurora
from rpi_xmas.tinsel.controller import MIN_INTERVAL, State, TreeController

LAYOUT = Layout.from_levels([1, 2, 3, 4, 9])


@pytest.fixture
def controller():
    return TreeController(LAYOUT, Settings(brightness=0.1, interval=0.1, pattern="twinkle"))


def test_starts_from_the_env_settings_and_on(controller):
    assert controller.state() == State(pattern="twinkle", brightness=0.1, interval=0.1, on=True)


def test_update_changes_only_what_is_given(controller):
    state = controller.update({"brightness": 0.5})
    assert state == State(pattern="twinkle", brightness=0.5, interval=0.1, on=True)
    assert controller.state() == state


def test_switching_pattern_starts_that_pattern(controller):
    controller.update({"pattern": "aurora"})
    assert isinstance(controller.pattern, Aurora)


def test_starting_disco_turns_speed_and_brightness_up_to_full(controller):
    state = controller.update({"pattern": "disco", "on": True})
    assert state == State(pattern="disco", brightness=1.0, interval=MIN_INTERVAL, on=True)


def test_disco_can_be_turned_down_again(controller):
    controller.update({"pattern": "disco"})
    controller.update({"brightness": 0.2})
    state = controller.update({"interval": 0.5})
    assert (state.brightness, state.interval) == (0.2, 0.5)


def test_leaving_disco_puts_speed_and_brightness_back(controller):
    controller.update({"pattern": "disco"})
    state = controller.update({"pattern": "aurora"})
    assert state == State(pattern="aurora", brightness=0.1, interval=0.1, on=True)
    # Only once: later changes stick when moving between ordinary patterns.
    controller.update({"brightness": 0.6})
    assert controller.update({"pattern": "rainbow"}).brightness == 0.6


def test_choosing_disco_twice_or_moving_its_sliders_still_goes_back(controller):
    controller.update({"pattern": "disco"})
    controller.update({"brightness": 0.7, "interval": 0.5})
    controller.update({"pattern": "disco"})
    state = controller.update({"pattern": "twinkle"})
    assert (state.brightness, state.interval) == (0.1, 0.1)


def test_values_sent_when_leaving_disco_win(controller):
    controller.update({"pattern": "disco"})
    state = controller.update({"pattern": "twinkle", "brightness": 0.5})
    assert (state.brightness, state.interval) == (0.5, 0.1)


def test_leaving_disco_set_in_env_keeps_the_env_levels():
    controller = TreeController(LAYOUT, Settings(brightness=0.1, interval=0.2, pattern="disco"))
    controller.update({"pattern": "disco"})  # choosing it on the phone turns it up
    state = controller.update({"pattern": "twinkle"})
    assert (state.brightness, state.interval) == (0.1, 0.2)


def test_values_sent_along_with_disco_win(controller):
    state = controller.update({"pattern": "disco", "brightness": 0.2})
    assert (state.brightness, state.interval) == (0.2, MIN_INTERVAL)


@pytest.mark.parametrize(
    "changes",
    [
        {"pattern": "techno"},
        {"brightness": 1.5},
        {"brightness": "bright"},
        {"interval": 0},
        {"interval": 5},
        {"on": "yes"},
        {"colour": "red"},
        {"brightness": True},
    ],
)
def test_rejects_bad_changes_and_keeps_the_old_state(controller, changes):
    before = controller.state()
    with pytest.raises(ValueError):
        controller.update(
            {"brightness": 0.9, **changes}
        )  # all or nothing: 0.9 isn't applied either
    assert controller.state() == before


def test_next_frame_plays_the_pattern_with_the_current_settings(controller):
    controller.update({"brightness": 0.3, "interval": 0.05})
    frame = controller.next_frame()
    assert len(frame.colours) == LAYOUT.pixels
    assert (frame.brightness, frame.interval) == (0.3, 0.05)


def test_off_shows_dark_frames(controller):
    controller.update({"on": False})
    frame = controller.next_frame()
    assert set(frame.colours) == {(0.0, 0.0, 0.0)}


def test_announce_plays_its_steps_before_the_pattern_carries_on(controller):
    red, dark = [(1.0, 0.0, 0.0)] * LAYOUT.pixels, [(0.0, 0.0, 0.0)] * LAYOUT.pixels
    controller.announce([(red, 0.5), (dark, 0.25)])
    first, second = controller.next_frame(), controller.next_frame()
    assert (first.colours, first.interval, first.brightness) == (red, 0.5, 0.1)
    assert (second.colours, second.interval) == (dark, 0.25)
    assert controller.next_frame().interval == 0.1  # back to the pattern


def test_announce_shows_even_when_the_tree_is_switched_off(controller):
    red = [(1.0, 0.0, 0.0)] * LAYOUT.pixels
    controller.update({"on": False})
    controller.announce([(red, 0.5)])
    assert controller.next_frame().colours == red
    assert controller.next_frame().colours == [(0.0, 0.0, 0.0)] * LAYOUT.pixels


def test_a_new_announce_replaces_one_still_playing(controller):
    red, blue = [(1.0, 0.0, 0.0)] * LAYOUT.pixels, [(0.0, 0.0, 1.0)] * LAYOUT.pixels
    controller.announce([(red, 0.5), (red, 0.5)])
    controller.announce([(blue, 0.5)])
    assert controller.next_frame().colours == blue
    assert controller.next_frame().interval == 0.1
