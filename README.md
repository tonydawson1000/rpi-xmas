# rpi-xmas 🎄

Two desktop Christmas trees, each driven by a Raspberry Pi Zero 2 W running Raspberry Pi OS Lite (64-bit, Trixie):

| Pi | Tree | Notes |
|---|---|---|
| `rudolph` | Pi Hut 3D Xmas Tree (red LEDs) | Plain GPIO, one LED per pin |
| `tinsel` | Pi Hut 3D RGB Xmas Tree | Addressable RGB LEDs over SPI; later the MQTT broker and web remote |

The code is a fresh start with current libraries. The old 2017 `xmas-tree` repository is archived.

## Layout

```text
src/rpi_xmas/common/    shared code (settings from .env)
src/rpi_xmas/patterns/  pattern library: twinkle, rainbow, aurora, solid colours, disco (pure maths, no hardware)
src/rpi_xmas/rudolph/   red tree: nested LEDBoard (tree.star, tree.lights by printed number, named rows)
src/rpi_xmas/tinsel/    RGB tree: APA102 driver, controller and Flask phone remote
systemd/                one user service per Pi
tests/                  run on gpiozero mock pins, no hardware needed
```

## Patterns (tinsel)

Set `XMAS_PATTERN` in tinsel's `.env`, then `systemctl --user restart rpi-xmas-tinsel`:

| Pattern | What it does |
|---|---|
| `twinkle` | Each LED slowly fades to a new festive colour, now and then resting dark |
| `rainbow` | Bands of rainbow colour rise slowly from the bottom of the tree to the star |
| `aurora` | Waves of green, teal and violet drift up the tree, like the northern lights |
| `twinkle-red`, `twinkle-green`, `twinkle-blue` | The twinkle in shades of one colour only |
| `red`, `green`, `blue` | Every LED one solid colour, standing still |
| `disco` ⚠️ | Bonkers: random LEDs jump to random colours at random brightness, every frame |

> ⚠️ **Flashing lights.** `disco` flashes 10+ times a second, which can trigger seizures in people with
> photosensitive epilepsy. The phone page asks before starting it; take the same care with `XMAS_PATTERN=disco`.

`XMAS_INTERVAL` is the time between frames: smaller is faster. To add a pattern, write a `Pattern` subclass in
`src/rpi_xmas/patterns/` (one `next_frame()` method), add it to `PATTERNS`, and add its name to a section in
`GROUPS` so it shows on the phone page.

## Phone remote (tinsel)

tinsel serves a small web page on port 5000: open `http://tinsel:5000` on a phone on the home Wi-Fi, then use
the browser's **Add to Home screen**. It picks the pattern and sets brightness, speed and on/off. Changes last
until the service restarts, then `.env` applies again. There is no login, so anyone on the home Wi-Fi can use it.

The code: `tinsel/controller.py` holds the state and rules (tested on its own), `tinsel/web.py` is a thin Flask
layer over it, and `tinsel/__main__.py` runs the web server (waitress) in a background thread next to the light
loop.

## On each Pi

Needs [uv](https://docs.astral.sh/uv/) (`curl -LsSf https://astral.sh/uv/install.sh | sh`, then `source ~/.local/bin/env`).
Run these in your clone (any folder works):

```bash
make setup                 # once: python3-lgpio from apt, .venv, dependencies, lingering services
cp .env.example .env       # once: then adjust brightness and speed
make install               # once: install and start this Pi's service (picked by hostname)
make deploy                # after each merge: git pull, sync dependencies, restart
make status                # service status and recent logs
make led-test              # rudolph: light each LED in turn to find a dead one
```

The RGB tree is very bright: on `tinsel`, `XMAS_BRIGHTNESS=0.1` to `0.2` in `.env` is plenty for a desk.

`lgpio` comes from apt because PyPI has no Python 3.13 wheel for the Pi; the venv can see system packages for that.

## Working on this repo

Changes reach `main` only through squash-merged pull requests with Conventional Commit titles.
See [CONTRIBUTING.md](CONTRIBUTING.md). After cloning, run `make hooks` once, and `make test` to run the tests.

Licensed under [MIT](LICENSE).
