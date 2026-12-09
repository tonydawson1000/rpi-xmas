# rpi-xmas 🎄

Two desktop Christmas trees, each driven by a Raspberry Pi Zero 2 W running Raspberry Pi OS Lite (64-bit, Trixie):

| Pi | Tree | Notes |
|---|---|---|
| `rudolph` | Pi Hut 3D Xmas Tree (red LEDs) | Plain GPIO, one LED per pin |
| `tinsel` | Pi Hut 3D RGB Xmas Tree | Addressable RGB LEDs over SPI; later the MQTT broker and web remote |

The code is a fresh start with current libraries. The old 2017 `xmas-tree` repository is archived.

## Working on this repo

Changes reach `main` only through squash-merged pull requests with Conventional Commit titles.
See [CONTRIBUTING.md](CONTRIBUTING.md). After cloning, run `make hooks` once.
