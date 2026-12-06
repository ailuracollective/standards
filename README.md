# GitHub standards

The origin for how issues and pull requests are written across `ailuracollective`.
The canonical contract is [CONTRACT.yml](.ailura/standards/contract.toml); each repository
copies the artifacts by hand.

| Artifact                             | What it decides                                       |
| ------------------------------------ | ----------------------------------------------------- |
| `.ailura/standards/contract.toml`    | the canonical issue and PR contract — source of truth |
| `.ailura/standards/guides/issues.md` | how an issue is written                               |
| `.github/ISSUE_TEMPLATE/*.yml`       | the forms in the issue chooser, plus `config.yml`     |
| `.github/PULL_REQUEST_TEMPLATE/`     | one form per title type, plus a default               |
| `.ailura/standards/labels.yml`       | removed; label state is CLI-generated, not AI-managed |
| `.github/CODEOWNERS`                 | who reviews a change                                  |

`.ailura/standards/overrides.example.toml` is the optional shape of a customization record
(see [below](#if-the-repository-deviates-from-the-standard)). The desired-adoption and
completed-source contracts for `.ailura/standards/manifest.toml` and
`.ailura/standards/manifest.lock` are in [docs/adoption-manifest.md](docs/adoption-manifest.md).
[`AGENTS.md`](AGENTS.md) holds the repository invariants and the commands to check a
change. Why the standard is shaped this way: [docs/background.md](docs/background.md).

## What this repository does not do

- **It does not propagate.** Copies are manual, so drift is the default.
- **It does not track adopters.** A list would go stale; read the repository itself.
- **It cannot require its own gate.** One account holds write access and `main` needs
  a code-owner review, so the policy job cannot be a required check
  (docs/enforcement.md).

Copying is not enforcement: the files are declarative, and only the installed workflow
checks anything. [docs/background.md](docs/background.md) explains why.

## Adopting it

Agent workflows can opt into the [PR delivery skill](docs/pr-delivery-skill.md).

Adoption is currently manual and the manifest/lock contracts are defined for future CLI
work; automatic adoption and lock generation are not implemented. The non-negotiables:

1. Replace `## Verification` in every PR template with evidence that fits the target.
2. Reconcile label vocabulary and policy inputs with the target repository.
3. Set `default-template` when the default form lives inside the directory.
4. Verify the copies against one pinned source revision.

Release automation and deployment are separate opt-in decisions. Google Release Please
is a common option for GitHub releases, not a requirement.

## If the repository deviates from the standard

A repository that changes nothing is done. To deviate, copy
`.ailura/standards/overrides.example.toml` to `.ailura/standards/overrides.toml` and declare what
changed and why. It declares; it does not configure — nothing reads it, including the
gate. See docs/customization.md for the levels and what each costs.

## Verifying an adoption

Checks are manual. Compare the copied artifacts against the pinned source revision and
verify templates, policy inputs, and remote labels by hand. Whether the gate is
*enforced* is a separate question; docs/enforcement.md has the commands and the trap.

## Changing the standard

Read [CONTRIBUTING.md](CONTRIBUTING.md) first: open an issue before a pull request. A
change to a shared artifact is finished only when it is mirrored, by hand, into the
adopting repositories you know of.

## Drift prevention

[CONTRACT.yml](.ailura/standards/contract.toml) is the source of truth. Here, CI checks that
templates match it:

```sh
uv run python scripts/validate_contract.py
```

A green linter is not enough: several invariants cross file boundaries, and
`AGENTS.md` lists them.

## Secrets

Dedicated tokens, one per function: `AILURA_PR_COMPLIANCE_TOKEN` writes the policy
comment, `AILURA_RELEASE_TOKEN` opens releases. Scope, identity, and revocation are in
[docs/releases.md](docs/releases.md).

## Licence

MIT — see [LICENSE](LICENSE). These files are meant to be copied into other projects,
and copying them should be unencumbered.
