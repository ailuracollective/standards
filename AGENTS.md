# AGENTS.md

Working instructions for agents and contributors. `README.md` is the human entry
point; the shared rules are split between `AGENTS.template.md` (agents and security),
`.ailura/standards/labels.yml` (labels and customization), and the skills (issue and PR
writing).

## Context

This file is read on every task, so anything conditional belongs in `docs/`
instead. Never read `uv.lock`, `.git/` or `.rumdl_cache/` as context; scope
searches with `rg` instead of reading everything.

When unsure how something should be written, see [how to do](todo/README.md): it holds
recommended shapes and is guidance, never contract.

## Repository

This repository is the source of the GitHub issue and pull request standards shared
across `ailuracollective`. There is no application code or build; validation is
source-only Python.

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

### The adopter file set is declared once

[.ailura/standards/adoption.toml](.ailura/standards/adoption.toml) is the record of every
file an adopting repository copies and how: `managed` (overwritten), `reconciled`
(merged by hand), or opt-in. Adding, renaming or moving a shared artifact means editing
it in the same change. `python -m cli.adoption.cli` reads it and CI checks it against the tree;
the script is internal and never copied.

### Enforcement lives in the installed workflow

The published files are declarative; the contract and the validator are internal and
not copied. In an adopting repository, enforcement is its installed `policy.yml` and
the `ailuracollective/actions` workflows it calls. Consume that dependency as a major
tag and move it deliberately; do not duplicate the action to remove the dependency:
docs/enforcement.md defines the compatibility expectations. Why the gate is installed:
docs/background.md.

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

Families and rules: `.ailura/standards/labels.yml`. It is the
canonical set; an adopting repository's `.github/labels.yml` adds its own labels and may
override fields of the standard ones. Adopters install
`templates/.github/workflows/labels.yml`; this repository runs its own copy at
`.github/workflows/labels.yml`, only on pushes to `main` that touch the label files.

### Release PRs and tokens

Release-please PRs are exempt by head ref (`release-please--branches--`), never by
actor. Keep `AILURA_PR_COMPLIANCE_TOKEN` and `AILURA_RELEASE_TOKEN` separate, and never
use `GITHUB_TOKEN` for either. Details: docs/releases.md.

## Security and workflows

`policy.yml` never executes code from the PR head. Organization rules:
`AGENTS.template.md`. Every job that runs steps sets `timeout-minutes: 10`; a
reusable-workflow call job cannot set one.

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
  description, and `aliases` kept after a rename.
- External references are supplemental: keep essential Ailura rules stated in this
  repository, link external material only for deeper or authoritative detail, and never
  copy third-party documentation wholesale.

```sh
git ls-files -z '*.yml' '*.yaml' | xargs -0 uv run yamlfix
uv run yamllint .
uv run rumdl check --fix .
uv run actionlint .github/workflows/*.yml
uv run python -m cli.workflows.cli
uv run python -m cli.contract.cli
uv run python -m cli.adoption.cli --check-source
uv run pytest
```

CI also runs the schema checks; `.github/workflows/ci.yml` is authoritative.

A green linter is not cross-file verification. The invariants that cross files:
contract ↔ templates, contract ↔ `policy.yml` inputs, title types ↔ PR templates,
contract labels ↔ `.ailura/standards/labels.yml` ↔ `type-labels`,
`AGENTS.template.md` ↔ skills,
release config ↔ manifest, CODEOWNERS ↔ permissions, required checks ↔ job names.

## Before changing the standard

Ask whether the change affects adopting repositories, the label vocabulary, template
structure, policy inputs, release behavior, workflow permissions, or branch protection.
If it does, update the documentation and validation in the same change.

Never assume a configured rule is enforced. Check branch protection and rulesets through
the GitHub API (docs/enforcement.md).

## Do not

- Change issue template field IDs casually.
- Put repository-specific CI commands into shared templates.
