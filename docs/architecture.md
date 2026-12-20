# Architecture

Where everything lives and how to extend the standard. `AGENTS.md` holds the invariants;
this file holds the reference. Why it is shaped this way: [background.md](background.md).

## What this repository is

The origin of the GitHub issue and pull request standards shared across
`ailuracollective`. There is no application code or build; validation is source-only
Python.

| File                                       | Owns                                |
| ------------------------------------------ | ----------------------------------- |
| `.ailura/standards/contract.toml`          | the canonical issue and PR contract |
| `.ailura/standards/adoption.toml`          | the adopter file set                |
| `.ailura/standards/labels.yml`             | the canonical label set             |
| `.github/ISSUE_TEMPLATE/*.yml`             | the issue forms                     |
| `.github/PULL_REQUEST_TEMPLATE/*.md`       | the PR forms                        |
| `.github/CODEOWNERS`                       | who reviews a change                |
| `.github/workflows/policy.yml`             | the gate applied to this repository |
| `.github/workflows/triage.yml`             | issue triage                        |
| `.github/workflows/ci.yml`                 | lint and format checks              |
| `.github/workflows/prepare.yml`            | workflow and template checks        |
| `.github/workflows/release.yml`            | when a release is cut               |
| `.github/workflows/labels.yml`             | syncing this repository's labels    |
| `release-please-config.json`               | the release type                    |
| `.release-please-manifest.json`            | the current version                 |
| `.agents/skills/*/`                        | opt-in agent procedures and files   |
| `.coderabbit.yaml`                         | the advisory review bot             |
| `orca.yaml`                                | Orca worktree setup and archive     |
| `cli/contract/`                            | contract drift detection            |
| `cli/workflows/`                           | workflow invariant checks           |
| `cli/adoption/`                            | copying the adopter file set        |
| `scripts/install.sh`                       | installing it from a POSIX shell    |
| `scripts/install.ps1`                      | installing it from PowerShell       |
| `cli/tests/`                               | behavior of every CLI validator     |
| `.ailura/standards/overrides.example.toml` | the reference customization shape   |
| `todo/`                                    | non-normative writing guidance      |

GitHub reads the templates and CODEOWNERS; CI reads the contract and the label set;
release-please reads the release files; agents read the skills.

## Normative and supplemental references

Normative, repository-owned rules live here: `AGENTS.md`/`AGENTS.template.md`, the
contract and templates, `.ailura/standards/labels.yml`, the skills, and `docs/`.
External references are supplemental. `todo/` is optional advice, never contract, and third-party
projects such as `ailuracollective/actions` or release-please define their own behavior.
The Ailura-side requirement this repository relies on is stated locally, with a link for
deeper or authoritative detail, so an external page moving or disappearing cannot remove
required behavior.

The validators live in `cli/`, split by responsibility into `adoption/` (manifest,
planning, applying), `contract/` (one module per checked domain) and `workflows/`
(loading and invariants). They run as modules, e.g. `uv run python -m cli.contract.cli`.

An adopting repository copies the artifacts declared in `adoption.toml`: the core set
(templates, policy and triage workflows, Dependabot config, label workflow and
`AGENTS.md`) and the opt-in ones it selects.
The adoption CLI (`python -m cli.adoption.cli`) performs that copy from a checkout of this repository: it reads
`.ailura/standards/adoption.toml`, fills in what is missing, overwrites only `managed`
files, and reports `reconciled` ones for a human merge. It is a dry run by default.
`scripts/install.sh` and `scripts/install.ps1` wrap it: they resolve a
local checkout or download this repository at a ref, find Python, and pass the options
through. The shell one runs on POSIX systems and on Windows through Git Bash, WSL or
MSYS2; the PowerShell one is the native Windows path and also runs on PowerShell 7
elsewhere.
`contract.toml` stays here: it is
internal to the standards source, and pull-request validation runs in the installed
`ailuracollective/actions` workflow, not from a copy in the target.

Agent skills are opt-in: `--opt-in` copies the whole `.agents/skills/<name>` directory,
including `references/`, `scripts/` and `assets/`. Labels are different:
`.ailura/standards/labels.yml` stays here and the labels workflow reads it by URL; an
adopting repository keeps only its optional `.github/labels.yml` overrides.

The validator is internal and not copied; `todo/` holds non-normative guidance, also not
copied; `ci.yml`, `release.yml`, the release files, `.coderabbit.yaml` and
`.github/CODEOWNERS` serve this repository only. CODEOWNERS is
optional and repository-specific. `templates/` holds the skeletons `ci.yml`,
`prepare.yml`, `release.yml`, `labels.yml`, `standard-sync.yml` and `orca.yaml`;
`AGENTS.template.md` is the root `AGENTS.md` skeleton, and the root `orca.yaml` extends
the Orca template with this repository's setup.
Copies are declarative: enforcement is the
installed `policy.yml`, the labels workflow, and the actions they call.

"Here" means this repository. "An adopting repository" means any repository that copied
these files — there may be none, one, or many. No adopter list is kept, on purpose; a
stale list reads as authoritative. docs/enforcement.md carries the method for checking
one repository.

## Portable guidance and optional integrations

Shared guidance is portable: `AGENTS.template.md` rules need no Ailura tool, command or
service, and state the optional integrations' prerequisites and behavior when absent.
Skills declare their environment requirements in the official `compatibility` field.
`cli.contract` checks the template's section remains.

Optional Ailura integrations, none a prerequisite for the guidance:

- **Supplemental writing guidance** (`ailuracollective/standards/todo`): needs network
  access to GitHub; advisory and ignored when unavailable.
- **Policy gate** (`policy.yml` + `ailuracollective/actions`): needs GitHub Actions,
  configured label/title inputs and `AILURA_PR_COMPLIANCE_TOKEN` for status comments;
  enforces title, label, body and `status:ready` rules when present, else conventions.
- **Label sync** (`templates/.github/workflows/labels.yml`): needs GitHub Actions and
  reads `.ailura/standards/labels.yml` by URL; merges overrides with
  `EndBug/label-sync` at a pinned commit, else labels are manual.
- **Standard sync** (`standard-sync.yml`, opt-in): needs `AILURA_SYNC_TOKEN`;
  `STANDARDS_REF` defaults to `latest-release`, and `STANDARDS_OPT_IN` lists installed
  optional artifacts only, so neither needs configuration for core-only sync; opens a
  draft pull request with reconciled drift reported, else copy with the adoption CLI.
- **CI/release templates** (opt-in) and **adoption CLI/installers**: need GitHub Actions
  (plus `AILURA_RELEASE_TOKEN` for release) or Python 3.12+/`uv`; neither is required to
  read or follow the guidance.

Facts that are easy to get wrong:

- **Label files are declarative too.** `.ailura/standards/labels.yml` is the
  canonical set; a repository's `.github/labels.yml` overrides it by name, and the labels
  workflow is what applies them. Editing a file changes no remote by itself.
- **`policy.yml` never runs code under review.** The action checks out the base branch,
  so nothing from the head reaches a runner holding a token.
- **`release.yml` is the only workflow that writes**, and the release files are the only
  ones a machine rewrites without a human-authored pull request.

## Where to look

- [contract.md](contract.md): the canonical contract, its validation and vocabularies.
- [adoption.md](adoption.md): copy rules, the manifest, divergences and syncing.
- [recipes.md](recipes.md): how-to recipes for extending the standard.
