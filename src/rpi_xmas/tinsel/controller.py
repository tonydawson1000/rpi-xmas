"""TreeController: what the tree is doing now, shared by the light loop and the web remote.

The web remote calls `update()` from its request threads; the light loop calls `next_frame()`
every frame. A lock keeps the two from tripping over each other (like `lock` in C#).

`announce()` cuts in with a short one-off sequence (such as flashing the IP address); the pattern
carries on where it was once the sequence has played.
"""

from collections import deque
from dataclasses import asdict, dataclass, replace
from threading import Lock

from rpi_xmas.common.config import Settings
from rpi_xmas.patterns import PATTERNS, Colour, Layout, Pattern, make_pattern
from rpi_xmas.patterns.base import OFF
from rpi_xmas.tinsel.announce import Step

MIN_INTERVAL, MAX_INTERVAL = 0.02, 1.0  # seconds between frames: fastest and slowest

# Settings a pattern brings with it when it's chosen: disco starts at full speed and brightness.
# The levels from before come back when you move on to another pattern.
ON_START: dict[str, dict] = {"disco": {"brightness": 1.0, "interval": MIN_INTERVAL}}


@dataclass(frozen=True)
class State:
    """Everything the remote can change. Immutable: `update()` swaps in a new one."""

    pattern: str
    brightness: float  # 0-1
    interval: float  # seconds between frames
    on: bool

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class Frame:
    """One frame for the light loop to show, and how long to wait before the next."""

    colours: list[Colour]
    brightness: float
    interval: float


class TreeController:
    def __init__(self, layout: Layout, settings: Settings):
        self.layout = layout
        self._lock = Lock()
        self._state = State(settings.pattern, settings.brightness, settings.interval, on=True)
        self.pattern: Pattern = make_pattern(settings.pattern, layout)
        self._announcing: deque[Step] = deque()
        self._before: dict = {}  # the levels to put back after a pattern in ON_START

    def state(self) -> State:
        with self._lock:
            return self._state

    def update(self, changes: dict) -> State:
        """Apply changes such as {"pattern": "rainbow", "brightness": 0.2}. All or nothing:
        any bad value raises ValueError and nothing changes. Choosing a pattern listed in ON_START
        applies its settings too, and leaving it puts the old ones back, unless `changes` sets
        them itself."""
        changes = validate(changes)
        with self._lock:
            if "pattern" in changes:
                changes = self._levels_for(changes["pattern"]) | changes
            self._state = replace(self._state, **changes)
            if "pattern" in changes:
                self.pattern = make_pattern(self._state.pattern, self.layout)
            return self._state

    def _levels_for(self, pattern: str) -> dict:
        """The speed and brightness that come with `pattern`. Call with the lock held."""
        if pattern not in ON_START:
            levels, self._before = self._before, {}
            return levels
        if not self._before:  # already set if this pattern is chosen twice: keep the originals
            self._before = {name: getattr(self._state, name) for name in ON_START[pattern]}
        return ON_START[pattern]

    def announce(self, steps: list[Step]) -> None:
        """Show these (colours, seconds) steps next, even if the tree is off. Replaces any
        sequence still playing."""
        with self._lock:
            self._announcing = deque(steps)

    def next_frame(self) -> Frame:
        with self._lock:
            state, pattern = self._state, self.pattern
            if self._announcing:
                colours, seconds = self._announcing.popleft()
                return Frame(colours, state.brightness, seconds)
            colours = pattern.next_frame() if state.on else [OFF] * self.layout.pixels
        return Frame(colours, state.brightness, state.interval)


def validate(changes: dict) -> dict:
    """Check each change and return them, or raise ValueError saying what's wrong."""
    unknown = set(changes) - {"pattern", "brightness", "interval", "on"}
    if unknown:
        raise ValueError(f"unknown setting(s): {', '.join(sorted(unknown))}")
    if "pattern" in changes and changes["pattern"] not in PATTERNS:
        raise ValueError(f"pattern must be one of: {', '.join(PATTERNS)}")
    if "brightness" in changes:
        _number(changes["brightness"], "brightness", 0.0, 1.0)
    if "interval" in changes:
        _number(changes["interval"], "interval", MIN_INTERVAL, MAX_INTERVAL)
    if "on" in changes and not isinstance(changes["on"], bool):
        raise ValueError("on must be true or false")
    return changes


def _number(value, name: str, low: float, high: float) -> None:
    # bool is a subclass of int in Python, so rule it out explicitly.
    if isinstance(value, bool) or not isinstance(value, int | float) or not low <= value <= high:
        raise ValueError(f"{name} must be a number from {low} to {high}")
