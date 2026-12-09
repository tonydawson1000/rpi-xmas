# rpi-xmas: single entry point. Run `make help` for targets.

.DEFAULT_GOAL := help
.PHONY: help hooks lint test changelog changelog-check git-host-settings setup install deploy status

HOST ?= $(shell hostname)
SERVICE := rpi-xmas-$(HOST).service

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
	sudo apt-get install -y python3-lgpio
	uv venv --system-site-packages --python /usr/bin/python3 --allow-existing
	uv sync --frozen --no-dev
	sudo loginctl enable-linger "$$USER"

install: ## Pi, once: link and start this host's service (HOST defaults to the hostname)
	systemctl --user link "$(CURDIR)/systemd/$(SERVICE)"
	systemctl --user enable --now $(SERVICE)

deploy: ## Pi: pull main, sync dependencies, restart this host's service
	git pull --ff-only
	uv sync --frozen --no-dev
	systemctl --user daemon-reload
	systemctl --user restart $(SERVICE)

status: ## Pi: show this host's service status and recent logs
	@systemctl --user status $(SERVICE) --no-pager || true
	@journalctl --user -u $(SERVICE) -n 20 --no-pager
