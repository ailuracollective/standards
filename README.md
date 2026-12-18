# Ailura GitHub Standards

The origin for how issues and pull requests are written across `ailuracollective`.
The canonical contract is [contract.toml](.ailura/standards/contract.toml), internal to
this repository; adopting repositories copy the shared artifacts by hand or read them
from here.

## Where to look

- [docs/architecture.md](docs/architecture.md) — file map, what is copied, what stays
  internal.
- [docs/customization.md](docs/customization.md) — label additions and deviation levels.
- [docs/adoption-manifest.md](docs/adoption-manifest.md) — manifest and lockfile
  contracts.
- [docs/enforcement.md](docs/enforcement.md) — whether a rule is actually enforced.
- [docs/background.md](docs/background.md) — why the standard is shaped this way.
- [docs/writing-skills.md](docs/writing-skills.md) — opt-in issue and PR writing skills.
- [docs/releases.md](docs/releases.md) — releases and the tokens they use.
- [CONTRIBUTING.md](CONTRIBUTING.md) — how to change the standard.
- [AGENTS.md](AGENTS.md) — repository invariants and the commands to check a change.

## What this repository does not do

- It does not propagate the standard files: copies are manual and drift by default.
  Labels are the exception, read from here by URL.
- It does not track adopters; a list would go stale.
- It cannot require its own gate (see docs/enforcement.md).

## Adopting it

Adoption is manual. Copy rules are in docs/architecture.md; the manifest and lock
contracts are in docs/adoption-manifest.md.

## Licence

MIT — see [LICENSE](LICENSE). The shared files are meant to be copied into other
projects, and copying them should be unencumbered.
