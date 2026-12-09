# rpi-xmas

Code for two desktop Christmas trees on Raspberry Pi Zero 2 W (Pi OS Lite 64-bit, Trixie, Python 3.13):
`rudolph` drives the red 3D tree over plain GPIO, `tinsel` drives the RGB 3D tree over SPI and later hosts MQTT and
a web remote. The Pis only `git pull` `main`.

## Rules

- Git workflow: never commit to `main`; branch as `<type>/<short-desc>`; commit only when asked.
  Conventional Commits with a required scope from: `rudolph tinsel common systemd scripts docs claude repo ci deps changelog`.
  Lowercase imperative subject, `!` when a Pi needs more than `git pull` (see CONTRIBUTING.md). Never use
  `--no-verify`, `--no-gpg-sign` or force-push. Before opening/updating a PR: `make changelog TITLE="<pr title>"`
  and commit `CHANGELOG.md`. Use the `conventional-pr` skill.
- The repo is public: never commit secrets, Wi-Fi details, tokens, emails or internal IPs.
- Pin every version (Python packages via the lockfile, pre-commit hooks, Actions by SHA).
- Python 3.13, uv, gpiozero 2 on the lgpio backend (apt `python3-lgpio`). Tests must run without hardware (gpiozero `MockFactory`).

## Commands

```bash
make help          # all targets
make hooks         # once after cloning
make lint          # every pre-commit hook on all files
make test          # pytest on mock GPIO pins
make deploy        # on a Pi: pull, sync, restart its service
make changelog TITLE="<pr title>"
make git-host-settings   # read-only; APPLY=1 applies description, topics and main protection
```
