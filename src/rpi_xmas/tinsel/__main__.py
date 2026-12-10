"""Run tinsel: the light loop plus the phone remote.

Two threads share one TreeController:
  - the web remote (waitress serving the Flask app on port XMAS_PORT, default 5000) changes it;
  - the light loop (main thread) shows its frames on the tree.
On Ctrl+C or `systemctl stop` the loop ends, the tree switches off, and the process exits.
"""

import contextlib
import signal
from threading import Event, Thread

from waitress import serve

from rpi_xmas.common.config import Settings
from rpi_xmas.tinsel import LAYOUT, RGBTree
from rpi_xmas.tinsel.controller import TreeController
from rpi_xmas.tinsel.web import create_app


def play(tree: RGBTree, controller: TreeController, stop: Event) -> None:
    """Show the controller's frames until `stop` is set."""
    while not stop.is_set():
        frame = controller.next_frame()
        tree.brightness = frame.brightness
        tree.show(frame.colours)
        stop.wait(frame.interval)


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
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    with RGBTree(brightness=settings.brightness) as tree, contextlib.suppress(KeyboardInterrupt):
        play(tree, controller, stop)


if __name__ == "__main__":
    main()
