"""Flashing the IP address's last number on the tree, so it can be found on a strange network."""

from rpi_xmas.patterns.base import OFF
from rpi_xmas.tinsel.announce import GREEN, RED, WHITE, ip_steps


def blinks(steps, colour):
    return sum(1 for colours, _ in steps if colours[0] == colour)


def test_starts_with_a_white_flash_then_counts_each_digit_in_green():
    steps = ip_steps("192.168.43.123", pixels=3)
    assert steps[0] == ([WHITE] * 3, 1.0)
    assert blinks(steps, GREEN) == 1 + 2 + 3
    assert blinks(steps, RED) == 0
    assert all(len(colours) == 3 for colours, _ in steps)
    assert steps[-1][0] == [OFF] * 3  # ends dark, then the pattern carries on


def test_zero_is_one_long_red_flash():
    steps = ip_steps("192.168.1.160", pixels=1)
    assert blinks(steps, GREEN) == 1 + 6
    assert blinks(steps, RED) == 1
    red = next(seconds for colours, seconds in steps if colours[0] == RED)
    green = next(seconds for colours, seconds in steps if colours[0] == GREEN)
    assert red > green


def test_blinks_stay_slow_enough_to_count():
    # Under 3 flashes a second keeps it well clear of the photosensitive-epilepsy range.
    steps = ip_steps("10.0.0.199", pixels=1)
    assert min(seconds for _, seconds in steps) >= 0.3
