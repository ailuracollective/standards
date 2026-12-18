# AGENTS.md

Working instructions for agents and contributors. `README.md` is the human entry
point; the shared rules are split between
[.ailura/agents/organization-conventions.md](.ailura/agents/organization-conventions.md)
(labels and customization), `templates/AGENTS.md` (agents and security), and the skills
(issue and PR writing).

## Repository

This repository is the source of the GitHub issue and pull request standards shared
across `ailuracollective`. There is no application code or build; validation and unit
tests are source-only Python.

It owns the shared standard that adopting repositories copy or read, and its own
infrastructure: `ci.yml`, `release.yml`, the release files, `templates/`, and
`.ailura/standards/overrides.example.toml`. File map and copy rules: docs/architecture.md;
why it is shaped this way: docs/background.md.

Root documents: `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md` (written by
release-please).

## Installing the standards in another repository

Follow the target repository's own agent instructions and preserve approved local
customizations. Do not copy the internal contract, validator, or overrides reference into
adopting repositories.

## Invariants

### The contract is the source

[contract.toml](.ailura/standards/contract.toml) is the source of truth for the issue and PR
contract. In this repository, CI checks the templates against it; if they disagree,
the template is wrong. It is internal and never copied. Reference:
docs/architecture.md.

### Adoption file contracts

[docs/adoption-manifest.md](docs/adoption-manifest.md) is the source of the manifest and
minimal lock schema definitions. Automatic adoption and lock generation are future work.

### Enforcement lives in the installed workflow

The published files are declarative; the contract and the validator are internal and
not copied. In an adopting repository, enforcement is its installed `policy.yml` and
the `ailuracollective/actions` workflows it calls. Details: docs/background.md,
docs/enforcement.md.

### Issues

Each issue type in the contract has exactly one template and one `title:` prefix; do
not derive a type from the filename. Procedure:
[.agents/skills/issue-writing/SKILL.md](.agents/skills/issue-writing/SKILL.md).
Reference: docs/architecture.md.

### Pull requests

`policy.yml` separates `type-labels` from `title-types`; do not combine them.
`breaking-change` is a title type and commit marker only. The body template resolves
from the title, not the label. Procedure:
[.agents/skills/pr-writing/SKILL.md](.agents/skills/pr-writing/SKILL.md); keep every
shared heading identical.

### Labels

Families and rules: organization-conventions.md. `.ailura/standards/labels.yml` is the
canonical set; an adopting repository's `.github/labels.yml` adds its own labels and may
override fields of the standard ones. The sync workflow lives in `templates/` and is not
installed here.

### Release PRs and tokens

Release-please PRs are exempt by head ref (`release-please--branches--`), never by
actor. Keep `AILURA_PR_COMPLIANCE_TOKEN` and `AILURA_RELEASE_TOKEN` separate, and never
use `GITHUB_TOKEN` for either. Details: docs/releases.md.

## Security and workflows

`policy.yml` never executes code from the PR head. Organisation rules:
`templates/AGENTS.md`. Every job here sets `timeout-minutes: 10`.

## Editing conventions

- YAML: two spaces, no tabs, no CRLF, `---` at the top, `"on":`, quoted six-digit hex
  colors without `#`, and the established family and field order. Do not let formatting
  tools rewrite `.ailura/standards/overrides.example.toml`.
- `.ailura/standards/overrides.example.toml` is the reference schema of a customization
  record, not a copied artifact; it declares and configures nothing.
- Issue and PR templates: follow the recipes in docs/architecture.md; keep shared
  headings identical.
- CODEOWNERS: keep the catch-all; it owns every path nothing else names.
- Label files: one entry per label, families in canonical order, a `[Ailura]`-prefixed
  description, and `aliases` kept for one sync after a rename.

```sh
uv run yamlfix -i '*.yml' -e '.cache/**' -e '.ailura/standards/overrides.example.toml' .
uv run mdlint check --fix --select MD060 . .github
taplo fmt
```

A green linter is not cross-file verification. The invariants that cross files:
contract ↔ templates, title types ↔ PR templates,
contract labels ↔ `.ailura/standards/labels.yml` ↔ `type-labels`,
conventions ↔ AGENTS template ↔ skills,
release config ↔ manifest, CODEOWNERS ↔ permissions, required checks ↔ job names.

## Before changing the standard

Ask whether the change affects adopting repositories, the label vocabulary, template
structure, policy inputs, release behavior, workflow permissions, or branch protection.
If it does, update the documentation and validation in the same change.

Never assume a configured rule is enforced. Check branch protection and rulesets through
the GitHub API (docs/enforcement.md).

## Do not

- Edit contract.toml without updating the templates and documentation.
- Introduce a second issue-title vocabulary.
- Change issue template field IDs casually.
- Let the shared PR headings drift.
- Put repository-specific CI commands into shared templates.
- Exempt release PRs by actor.
- Merge the PR and release tokens.
- Treat a green lint run as cross-file verification.
- Overwrite an adopting repository's customized standard without reconciling it.
- Copy `contract.toml` or `overrides.example.toml` into an adopting repository.
