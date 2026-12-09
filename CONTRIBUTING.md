# Contributing

How changes get to `main`. This is the same Git workflow as Tony's IDP repositories, sized for a hobby project.

## One-time setup

1. Tools: `git`, `make`, `pre-commit` and `git-cliff` (`pipx install pre-commit git-cliff`). Sign your commits
   (SSH signing is simplest: `git config gpg.format ssh`, `git config user.signingkey ~/.ssh/id_ed25519.pub`,
   `git config commit.gpgsign true`).
2. In the repo: `make hooks`. This installs the `pre-commit` and `commit-msg` hooks.

The Pis only ever `git pull` `main`, so they need neither the hooks nor signing.

## The flow

```bash
git switch -c feat/short-desc                               # <type>/<short-desc>
# ...change, commit as often as you like (each commit message is checked)...
make lint                                                   # same gates as the hooks, all files
make changelog TITLE="feat(rudolph): add a twinkle pattern"
git commit -am "chore(changelog): update"                   # changelog commits are excluded from the changelog
git push -u origin HEAD
# Open a pull request on GitHub, titled exactly as TITLE above.
```

After the checks pass, **squash merge** on GitHub. The PR title becomes the one commit on `main`, and the
branch is deleted. If you edit the PR title later, run `make changelog TITLE="<new title>"` again and push.

## Commit and PR title format

```text
<type>(<scope>)[!]: <lowercase imperative subject>

[optional body: why]

[optional footers]
BREAKING CHANGE: <what you must do on the Pis>
Refs: #123
```

### Types

`feat` `fix` `perf` `refactor` `docs` `test` `build` `ci` `chore` `revert`

### Scopes (required)

| Scope | Area |
|---|---|
| `rudolph` | Code and config only for the red tree Pi |
| `tinsel` | Code and config only for the RGB tree Pi (including MQTT and the web remote) |
| `common` | Code shared by both trees |
| `systemd` | Service and timer unit files |
| `scripts` | `scripts/`, `Makefile` |
| `docs` | `README.md`, `CONTRIBUTING.md` and other documentation |
| `claude` | `CLAUDE.md`, `.claude/` skills and settings |
| `repo` | Repository-wide files: `.gitignore`, `.gitattributes`, pre-commit and lint config |
| `ci` | `.github/` workflows, rulesets and templates |
| `deps` | Library, tool and version bumps |
| `changelog` | Changelog regeneration (excluded from the changelog itself) |

Adding a type or scope means updating `.pre-commit-config.yaml`, the PR title check
(`.github/workflows/pr-checks.yml`) and this page together.

### Breaking changes

Add `!` after the scope when a Pi needs more than `git pull` to pick the change up, for example a new system
package, a changed `.env` setting, a renamed service, or a wiring change.

## What `main` enforces

The settings are code (`.github/rulesets/main.json`, `scripts/git-host-settings.sh`) and are applied with
`make git-host-settings APPLY=1`.

| Rule | Effect |
|---|---|
| Pull request required, squash merge only | No direct pushes; one commit per PR |
| Required checks: **PR title**, **Changelog**, **Lint**, **Test** | Conventional title, `CHANGELOG.md` includes it, hooks and tests pass |
| Signed commits | Unsigned commits are rejected on `main` (GitHub signs squash merges) |
| Linear history, no force push, no deletion | History can't be rewritten |
| No bypass | Applies to admins too |

## Never

- `git commit --no-verify`, `--no-gpg-sign`, or force-pushing a shared branch
- Editing `CHANGELOG.md` by hand
- Committing secrets, Wi-Fi details, tokens or internal IPs (gitleaks and `.gitignore` back this up)
