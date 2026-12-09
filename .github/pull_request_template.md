<!-- markdownlint-disable MD041 -- PR template; GitHub supplies the title -->
<!--
PR title = the squash-merge commit on main. It must be a Conventional Commit, e.g.
  feat(rudolph): add a twinkle pattern
  fix(tinsel)!: switch the rgb driver to hardware spi
See CONTRIBUTING.md for types and scopes.
-->

## What and why

<!-- One or two sentences. Link issues with "Refs: #123". -->

## Effect on the trees

<!-- Which Pi(s) change (rudolph, tinsel, both) and what to run on them after `git pull`. -->

## Checklist

- [ ] PR title is a Conventional Commit; `!` added if a Pi needs manual steps (breaking change)
- [ ] `make changelog` run and `CHANGELOG.md` committed
- [ ] `make lint` passes locally
- [ ] Nothing private committed: no Wi-Fi details, passwords, tokens or internal IPs
