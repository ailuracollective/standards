# AGENTS.md

Working instructions for agents and contributors. `README.md` is the human entry
point; the shared rulebook is
[.ailura/agents/organization-conventions.md](.ailura/agents/organization-conventions.md).

## Repository

This repository is the source of the GitHub issue and pull request standards shared
across `ailuracollective`. There is no application code or build; validation and unit
tests are source-only Python.

It owns the shared standard — the `.github/` artifacts listed in the organisation
conventions — and its own infrastructure: `ci.yml`, `release.yml`, the release files,
`templates/`, and `.ailura/standards/overrides.example.toml`. File map and copy rules:
docs/architecture.md; why it is shaped this way: docs/background.md.

Root documents: `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md` (written by
release-please).

## Installing the standards in another repository

Read [docs/install-standards.md](docs/install-standards.md) before changing a target.
Follow the target's own agent instructions, preserve approved local customizations, and
do not copy the internal contract or adoption validators.

## Invariants

### The contract is the source

[contract.toml](.ailura/standards/contract.toml) is the source of truth for the issue and PR
contract: sections, type-specific deltas, and taxonomy. In this repository, CI checks
the templates against it; if they disagree, the template is wrong.

```text
CONTRACT.yml → issue/PR templates → policy/validation → GitHub workflow
```

### Adoption file contracts

[docs/adoption-manifest.md](docs/adoption-manifest.md) is the source of the manifest and
minimal lock schemas; valid examples live under `examples/adoption/`. Automatic adoption
and lock generation are future work. The adoption validator and its fixtures are internal
source-only checks and are not installed in adopters.

### Enforcement lives in the installed workflow

The published files are declarative. `CONTRACT.yml`, `ISSUE_STANDARD.md`, the
templates, `labels.yml` and the conventions check nothing by themselves; the validator
is internal and not copied. In an adopting repository, the only enforcement is its
installed `policy.yml` and the `ailuracollective/actions` workflows it calls.

### Issues

Each issue type in the contract has exactly one template and one `title:` prefix. Do
not derive a type from the filename: `bug.yml`, `maintenance.yml` and `investigation.yml`
are historical. Sections and deltas are in CONTRACT.yml and ISSUE_STANDARD.md.

### Pull requests

`policy.yml` separates `type-labels` (the GitHub labels) from `title-types` (the title
grammar and template resolution). Do not combine them. `breaking-change` is a title type
and a commit marker, not an issue type, a branch type, or a `type:*` label.

The body template resolves from the title, not the label. The common headings, required
and optional, are in the organisation conventions; keep every shared heading identical.

### Labels

`chore`, `test` and `spike` share `type:task` (why: docs/background.md). The manifest
role, the families, and the rules for `type:*` and `complexity:*` are in the organisation
conventions.

### Release PRs and tokens

Release-please PRs are exempt from PR policy by head ref
(`release-please--branches--`), never by actor. Policy comments use
`AILURA_PR_COMPLIANCE_TOKEN`; releases use `AILURA_RELEASE_TOKEN`. Keep them separate,
and do not use `GITHUB_TOKEN` for either. Details: docs/releases.md.

## Security and workflows

`policy.yml` checks policy without executing code from the PR head. Do not change that.
The organisation's workflow rules are in the conventions; every job here sets
`timeout-minutes: 10`.

## Editing conventions

- YAML: two spaces, no tabs, no CRLF, `---` at the top, `"on":`, quoted six-digit hex
  colors without `#`, and the established family and field order. Do not let formatting
  tools rewrite `.ailura/standards/overrides.example.toml`.
- `.ailura/standards/overrides.example.toml` is the schema of a customization record; it
  declares and configures nothing.
- Issue templates: preserve top-level key order, unique kebab-case field IDs,
  required/optional semantics, and the contract's section order. A field ID is a URL
  fragment.
- PR templates: preserve the shared headings exactly. A new type needs its template, its
  title/branch vocabulary, an existing `type:*` label, and every consuming policy input
  updated.
- CODEOWNERS: keep the catch-all; it owns every path nothing else names.

```sh
uv run yamlfix -i '*.yml' -e '.cache/**' -e '.ailura/standards/overrides.example.toml' .
uv run mdlint check --fix --select MD060 . .github
uv run python scripts/validate_adoption.py
uv run python -m unittest discover -s tests -v
taplo fmt
```

A green linter is not cross-file verification. The invariants that cross files:
contract ↔ templates, template labels ↔ `labels.yml`, title types ↔ PR templates,
`type-labels` ↔ remote labels, release config ↔ manifest, CODEOWNERS ↔ permissions,
required checks ↔ job names.

## Before changing the standard

Ask whether the change affects adopting repositories, the label vocabulary, template
structure, policy inputs, release behavior, workflow permissions, or CODEOWNERS and
branch protection. If it does, update the documentation and validation in the same
change.

Never assume a configured rule is enforced. Check branch protection and rulesets through
the GitHub API (docs/enforcement.md).

## Do not

- Edit CONTRACT.yml without updating the templates and documentation.
- Introduce a second issue-title vocabulary.
- Change issue template field IDs casually.
- Let the shared PR headings drift.
- Put repository-specific CI commands into shared templates.
- Exempt release PRs by actor.
- Merge the PR and release tokens.
- Treat a green lint run as cross-file verification.
- Overwrite an adopting repository's customized standard without reconciling it.
