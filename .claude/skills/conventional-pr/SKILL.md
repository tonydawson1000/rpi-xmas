---
name: conventional-pr
description: Commit work and open or update a pull request following this repo's Git workflow - feature branch, Conventional Commits with a required scope, regenerated CHANGELOG.md, push, and a PR whose title is the squash-merge commit. Use when the user asks to commit, open a PR, or "ship" changes. Never merges.
---

# Conventional commit + PR

Rules: `CONTRIBUTING.md` (types, scopes, breaking-change definition). Only commit or push when the user asked.

1. **Branch:** if on `main`, `git switch -c <type>/<short-desc>`. Never commit to `main`.
2. **Review the diff:** `git status`, `git diff`. Make sure no secrets, Wi-Fi details, tokens, emails or internal IPs
   are included. Check that the README updates required by the change are there.
3. **Pick the PR title** (it becomes the squash commit on `main`): `type(scope)[!]: lowercase imperative subject`, using a
   scope from the allowed list. Add `!` if a Pi needs more than `git pull`. Propose it to the user if it's ambiguous.
4. **Gates:** `make lint` (never `--no-verify`).
5. **Commit** the work (signed by git config; never `--no-gpg-sign`). Small logical commits are fine. Each message must
   pass the commit-msg hook. End messages with the attribution footer this session specifies.
6. **Changelog:** `make changelog TITLE="<pr title>"`, then commit with `chore(changelog): update`.
7. **Push and PR** (ask before pushing): `git push -u origin HEAD`, then open the pull request on GitHub with the PR
   title. Fill the PR template honestly, including what to run on each Pi after `git pull`.
8. **Checks:** watch the PR checks, or ask the user to check them. If **Changelog** fails (for example after a title
   edit or rebase onto a newer `main`), re-run step 6 and push.
9. **Never merge.** Tell the user it's ready to squash merge on GitHub.
