# Ailura GitHub Standards

The origin for how issues and pull requests are written across `ailuracollective`.
Status: active

The canonical contract is [contract.toml](.ailura/standards/contract.toml), internal to
this repository; adopting repositories copy the shared artifacts with the adoption CLI
(reconciled files are merged by hand) or read them from here.

## Where to look

- [docs/architecture.md](docs/architecture.md) — file map, plus [contract](docs/contract.md),
  [adoption](docs/adoption.md) and [recipes](docs/recipes.md).
- [docs/enforcement.md](docs/enforcement.md) — whether a rule is actually enforced.
- [docs/security-engineering-standard.md](docs/security-engineering-standard.md) — central
  security engineering requirements for Ailura-maintained projects; not an adopter artifact.
- [docs/background.md](docs/background.md) — why the standard is shaped this way.
- [docs/interoperability.md](docs/interoperability.md) — composing with ODD/Gentle-AI
  without depending on it.
- [docs/releases.md](docs/releases.md) — releases and the tokens they use.
- [CONTRIBUTING.md](CONTRIBUTING.md) — how to change the standard.
- [AGENTS.md](AGENTS.md) — repository invariants and the commands to check a change.
- [how to do](todo/README.md) — non-normative guidance to consult when unsure how to
  write something; never copied into adopting repositories.

## What this repository does not do

- It does not push the standard files: the adoption CLI copies them from a checkout,
  or an optional sync workflow in the adopter opens a pull request with the copy.
  Copies drift by default; labels are the exception, read from here by URL.
- It does not track adopters; a list would go stale.
- It cannot require its own gate: one account holds write access, so the policy job is
  not a required check.

## Adopting it

Adoption is manual: from a checkout, run
`uv run python -m cli.adoption.cli /path/to/target --write`. Copy rules are in
docs/adoption.md. `install.sh` uses `uv` when available, and otherwise installs
`pydantic` and `cyclopts` with `pip` if the interpreter lacks them.

## License

MIT — see [LICENSE](LICENSE). The shared files are meant to be copied into other
projects, and copying them should be unencumbered.
