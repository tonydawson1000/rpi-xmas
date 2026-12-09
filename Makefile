# rpi-xmas: single entry point. Run `make help` for targets.

.DEFAULT_GOAL := help
.PHONY: help hooks lint test changelog changelog-check git-host-settings setup install unit deploy status led-test

HOST ?= $(shell hostname)
SERVICE := rpi-xmas-$(HOST).service
UNIT_DIR := $(HOME)/.config/systemd/user

help: ## Show this help
	@awk 'BEGIN {FS = ":.*##"; printf "Usage: make <target>\n\n"} \
	  /^[a-zA-Z_-]+:.*##/ { printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2 }' $(MAKEFILE_LIST)

hooks: ## Install pre-commit + commit-msg (Conventional Commits) git hooks
	@pre-commit install

lint: ## Run every pre-commit hook against all files
	@pre-commit run --all-files

test: ## Run the tests on mock GPIO pins (no hardware needed)
	@uv run pytest

changelog: ## Regenerate CHANGELOG.md from main + this branch's PR title (TITLE="type(scope): ...")
	@scripts/changelog.sh "$(TITLE)"

changelog-check: ## Fail if CHANGELOG.md is out of date (what the PR check runs)
	@CHECK=1 scripts/changelog.sh "$(TITLE)"

git-host-settings: ## Show GitHub description, merge settings + main protection (APPLY=1 to apply)
	@APPLY=$(APPLY) scripts/git-host-settings.sh

# --- On the Pis -------------------------------------------------------------------------------------

setup: ## Pi, once: system packages, venv (sees apt's lgpio), dependencies, lingering user services
	@command -v uv >/dev/null || { echo "uv not found: curl -LsSf https://astral.sh/uv/install.sh | sh && source ~/.local/bin/env" >&2; exit 1; }
	sudo apt-get install -y python3-lgpio
	uv venv --system-site-packages --python /usr/bin/python3 --allow-existing
	uv sync --frozen --no-dev
	sudo loginctl enable-linger "$$USER"

install: unit ## Pi, once: install and start this host's service (HOST defaults to the hostname)
	systemctl --user enable --now $(SERVICE)

unit: ## Pi: write this host's service to ~/.config/systemd/user, pointing at this clone
	@test -f "systemd/$(SERVICE)" || { echo "No systemd/$(SERVICE): set HOST=rudolph or HOST=tinsel" >&2; exit 1; }
	mkdir -p "$(UNIT_DIR)"
	sed 's|@REPO@|$(CURDIR)|g' "systemd/$(SERVICE)" > "$(UNIT_DIR)/$(SERVICE)"
	systemctl --user daemon-reload

deploy: ## Pi: pull main, sync dependencies, restart this host's service
	git pull --ff-only
	uv sync --frozen --no-dev
	$(MAKE) unit
	systemctl --user restart $(SERVICE)

status: ## Pi: show this host's service status and recent logs
	@systemctl --user status $(SERVICE) --no-pager || true
	@# --user-unit reads the system journal (Pi OS keeps it volatile, so there is no per-user journal file).
	@journalctl --user-unit $(SERVICE) -n 20 --no-pager

led-test: ## Pi (rudolph): light each LED in turn to find dead ones (pauses the service meanwhile)
	@test "$(HOST)" = rudolph || { echo "led-test is for rudolph (set HOST=rudolph to force)" >&2; exit 1; }
	@active=$$(systemctl --user is-active $(SERVICE) 2>/dev/null); \
	if [ "$$active" = active ]; then systemctl --user stop $(SERVICE); fi; \
	.venv/bin/rudolph-led-test; rc=$$?; \
	if [ "$$active" = active ]; then systemctl --user start $(SERVICE); fi; \
	exit $$rc
