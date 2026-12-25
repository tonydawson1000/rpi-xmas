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
| `twinkle-rainbow`, `twinkle-aurora` | The same moving colours, but each LED fades in and out on its own |
| `twinkle-red`, `twinkle-green`, `twinkle-blue` | The twinkle in shades of one colour only |
| `red`, `green`, `blue` | Every LED one solid colour, standing still |
| `disco` ⚠️ | Bonkers: random LEDs jump to random colours at random brightness, every frame |

> ⚠️ **Flashing lights.** `disco` flashes many times a second, which can trigger seizures in people with
> photosensitive epilepsy. Starting it from the phone also turns speed and brightness up to 100%, until
> you choose another pattern. The phone page asks before starting it; take the same care with `XMAS_PATTERN=disco`.

`XMAS_INTERVAL` is the time between frames: smaller is faster. To add a pattern, write a `Pattern` subclass in
`src/rpi_xmas/patterns/` (one `next_frame()` method), add it to `PATTERNS`, and add its name to a section in
`GROUPS` so it shows on the phone page. `STYLES` lists the patterns with a solid/twinkle switch.

## Phone remote (tinsel)

tinsel serves a small web page on port 5000: open `http://tinsel:5000` on a phone on the home Wi-Fi, then use
the browser's **Add to Home screen**. It picks the pattern and sets brightness, speed and on/off. Rainbow and
Aurora also have a **Solid / Twinkle** switch, which appears once one of them is chosen. Changes last
until the service restarts, then `.env` applies again. There is no login, so anyone on the same Wi-Fi can use
it, including the Wi-Fi page.

The code: `tinsel/controller.py` holds the state and rules (tested on its own), `tinsel/web.py` is a thin Flask
layer over it, and `tinsel/__main__.py` runs the web server (waitress) in a background thread next to the light
loop.

## Taking tinsel on the road

tinsel can go to someone else's house and still be driven from your phone. The phone's hotspot is the safety
net: tinsel always knows it, so if it can't find any other network it knows, it joins the hotspot.

**Once, at home** (on tinsel, in the clone, after `make deploy`):

1. On the phone, set the hotspot to **2.4 GHz** (the Zero 2 W has no 5 GHz) and **WPA2** security
   (Samsung: Settings, Connections, Mobile Hotspot and Tethering, Mobile Hotspot, Configure).
2. `make wifi-setup`: installs the Wi-Fi helper and its sudoers rule, and makes sure Avahi is running so
   `tinsel.local` works.
3. `make wifi-hotspot`: type the hotspot's name and password. They are saved by NetworkManager on the Pi only.
4. `make wifi-list`: check you see your home network and the hotspot (`xmas-<name>`, priority -10).
5. `make deploy` (or `systemctl --user restart rpi-xmas-tinsel`) so the remote has the Wi-Fi page.

**At a friend's house:**

1. Turn on the hotspot and plug tinsel in. It looks for a known network, finds only the hotspot, and joins it
   within a minute or so. The tree flashes the last number of its address (see below).
2. On the phone, open `http://tinsel.local:5000` and tap **📶 Wi-Fi settings** at the bottom.
3. Tap **Scan for networks**, pick their Wi-Fi, type the password and tap **Join**.
4. tinsel switches over and the page goes quiet. Join the phone to the same Wi-Fi, turn the hotspot off, and
   open `http://tinsel.local:5000` again (or the address the tree flashes).

If the password was wrong, tinsel forgets that network and goes back to the hotspot within about a minute, so
you can't lock yourself out. Networks added this way are remembered (priority 0, above the hotspot), so next
visit tinsel joins them by itself.

**Reading the flashed address.** Whenever tinsel gets a new IP address it shows the last number on the tree:
one white flash, then for each digit some green blinks (3 blinks = 3) and a long red flash for 0. Your phone's
own address on the same Wi-Fi gives you the first three numbers (Settings, Wi-Fi, tap the network). The
Wi-Fi page has a button to flash it again. `XMAS_FLASH_IP=0` in `.env` turns it off.

`tinsel.local` uses mDNS (Avahi on the Pi). Recent Android versions resolve it, but if your browser can't,
use the flashed address instead.

How it works: `tinsel/wifi.py` reads the current network and calls `scripts/tinsel-wifi`, a small helper that
`make wifi-setup` installs root-owned at `/usr/local/sbin/tinsel-wifi`. A sudoers rule lets the service run
that one file, and the helper checks every input again. Rerun `make wifi-setup` when the helper changes.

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
make wifi-setup            # tinsel, once: Wi-Fi page helper and tinsel.local (see above)
```

The RGB tree is very bright: on `tinsel`, `XMAS_BRIGHTNESS=0.1` to `0.2` in `.env` is plenty for a desk.

`lgpio` comes from apt because PyPI has no Python 3.13 wheel for the Pi; the venv can see system packages for that.

## Working on this repo

Changes reach `main` only through squash-merged pull requests with Conventional Commit titles.
See [CONTRIBUTING.md](CONTRIBUTING.md). After cloning, run `make hooks` once, and `make test` to run the tests.

Licensed under [MIT](LICENSE).
