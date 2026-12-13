"""Run tinsel: the light loop plus the phone remote.

Three threads share one TreeController:
  - the web remote (waitress serving the Flask app on port XMAS_PORT, default 5000) changes it;
  - the IP watcher flashes the IP address's last number on the tree whenever it changes, so
    tinsel can be found on a new network (XMAS_FLASH_IP=0 turns this off);
  - the light loop (main thread) shows its frames on the tree.
On Ctrl+C or `systemctl stop` the loop ends, the tree switches off, and the process exits.
"""

import contextlib
import signal
from collections.abc import Callable
from threading import Event, Thread

from waitress import serve

from rpi_xmas.common.config import Settings
from rpi_xmas.tinsel import LAYOUT, RGBTree
from rpi_xmas.tinsel.announce import ip_steps
from rpi_xmas.tinsel.controller import TreeController
from rpi_xmas.tinsel.web import create_app
from rpi_xmas.tinsel.wifi import current_ip


def play(tree: RGBTree, controller: TreeController, stop: Event) -> None:
    """Show the controller's frames until `stop` is set."""
    while not stop.is_set():
        frame = controller.next_frame()
        tree.brightness = frame.brightness
        tree.show(frame.colours)
        stop.wait(frame.interval)


def watch_ip(
    controller: TreeController,
    stop: Event,
    get_ip: Callable[[], str | None] = current_ip,
    every: float = 5.0,
) -> None:
    """Flash the IP on the tree at start and whenever tinsel gets a new one, until `stop` is set.
    A short drop-out back to the same address doesn't flash it again."""
    last = None
    while not stop.is_set():
        ip = get_ip()
        if ip and ip != last:
            controller.announce(ip_steps(ip, controller.layout.pixels))
            last = ip
        stop.wait(every)


def main() -> None:
    settings = Settings.from_env()
    controller = TreeController(LAYOUT, settings)  # fails fast on a misspelt XMAS_PATTERN
    app = create_app(controller)
    # daemon=True: the web thread ends when the light loop does, like a background thread in .NET.
    web = Thread(
        target=serve, args=(app,), kwargs={"host": "0.0.0.0", "port": settings.port}, daemon=True
    )
    web.start()

    stop = Event()
    if settings.flash_ip:
        Thread(target=watch_ip, args=(controller, stop), daemon=True).start()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    with RGBTree(brightness=settings.brightness) as tree, contextlib.suppress(KeyboardInterrupt):
        play(tree, controller, stop)


if __name__ == "__main__":
    main()
