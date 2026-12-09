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
src/rpi_xmas/rudolph/   red tree: gpiozero LEDBoard on GPIO2 + GPIO4-27
src/rpi_xmas/tinsel/    RGB tree (driver to come)
systemd/                one user service per Pi
tests/                  run on gpiozero mock pins, no hardware needed
```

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

`lgpio` comes from apt because PyPI has no Python 3.13 wheel for the Pi; the venv can see system packages for that.

## Working on this repo

Changes reach `main` only through squash-merged pull requests with Conventional Commit titles.
See [CONTRIBUTING.md](CONTRIBUTING.md). After cloning, run `make hooks` once, and `make test` to run the tests.

Licensed under [MIT](LICENSE).
