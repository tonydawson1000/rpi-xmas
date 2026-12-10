"""TreeController: the remote's 'model'. Plain Python, so it's tested without Flask or hardware."""

import pytest

from rpi_xmas.common.config import Settings
from rpi_xmas.patterns import Layout
from rpi_xmas.patterns.aurora import Aurora
from rpi_xmas.tinsel.controller import State, TreeController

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
