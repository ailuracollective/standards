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
| `.github/workflows/ci.yml`                 | lint and format checks              |
| `.github/workflows/release.yml`            | when a release is cut               |
| `.github/workflows/labels.yml`             | syncing this repository's labels    |
| `release-please-config.json`               | the release type                    |
| `.release-please-manifest.json`            | the current version                 |
| `.agents/skills/*/SKILL.md`                | opt-in agent procedures             |
| `.coderabbit.yaml`                         | the advisory review bot             |
| `cli/contract/`                            | contract drift detection            |
| `cli/workflows/`                           | workflow invariant checks           |
| `cli/adoption/`                            | copying the adopter file set        |
| `scripts/install.sh`                       | installing it from a POSIX shell    |
| `scripts/install.ps1`                      | installing it from PowerShell       |
| `cli/tests/test_adopt.py`                  | behavior of the adoption CLI        |
| `cli/tests/test_validate_workflows.py`     | workflow validator behavior         |
| `.ailura/standards/overrides.example.toml` | the reference customization shape   |
| `SECURITY.md`                              | central security engineering requirements; not copied to adopters |
| `todo/`                                    | non-normative writing guidance      |

GitHub reads the templates and CODEOWNERS; CI reads the contract and the label set;
release-please reads the release files; agents read the skills.

## Normative and supplemental references

Normative, repository-owned rules live here: `SECURITY.md`,
`AGENTS.md`/`AGENTS.template.md`, the contract and templates,
`.ailura/standards/labels.yml`, the skills, and `docs/`. External references are
supplemental. `todo/` is optional advice, never contract, and third-party
projects such as `ailuracollective/actions` or release-please define their own behavior.
The Ailura-side requirement this repository relies on is stated locally, with a link for
deeper or authoritative detail, so an external page moving or disappearing cannot remove
required behavior.

The validators live in `cli/`, split by responsibility into `adoption/` (manifest,
planning, applying), `contract/` (one module per checked domain) and `workflows/`
(loading and invariants). They run as modules, e.g. `uv run python -m cli.contract.cli`.

An adopting repository copies the issue and pull request templates and `policy.yml`
(inputs reconciled), and installs `AGENTS.template.md` as its root `AGENTS.md`.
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

Agent skills are opt-in: `--opt-in` copies `.agents/skills/<name>/SKILL.md` when
the destination's agent supports project-local skills. Labels are different:
`.ailura/standards/labels.yml` stays here and the labels workflow reads it by URL; an
adopting repository keeps only its optional `.github/labels.yml` overrides.

The validator is internal and not copied; `todo/` holds non-normative guidance, also not
copied; `ci.yml`, `release.yml`, the release files, `.coderabbit.yaml` and
`.github/CODEOWNERS` serve this repository only. CODEOWNERS is
optional and repository-specific. `templates/` holds the workflow skeletons `ci.yml`,
`release.yml`, `labels.yml` and `standard-sync.yml`; `AGENTS.template.md` is the root
`AGENTS.md` skeleton.
Copies are declarative: enforcement is the
installed `policy.yml`, the labels workflow, and the actions they call.

"Here" means this repository. "An adopting repository" means any repository that copied
these files — there may be none, one, or many. No adopter list is kept, on purpose; a
stale list reads as authoritative. docs/enforcement.md carries the method for checking
one repository.

## Portable guidance and optional integrations

Shared guidance is portable: `AGENTS.template.md` and the opt-in
`.agents/skills/*/SKILL.md` rules need no Ailura tool, command or service, and each file
states its optional integrations' prerequisites and behavior when absent. `cli.contract`
checks those sections remain.

Optional Ailura integrations, none a prerequisite for the guidance:

- **Supplemental writing guidance** (`ailuracollective/standards/todo`): needs network
  access to GitHub; advisory and ignored when unavailable.
- **Policy gate** (`policy.yml` + `ailuracollective/actions`): needs GitHub Actions,
  configured label/title inputs and `AILURA_PR_COMPLIANCE_TOKEN` for status comments;
  enforces title, label, body and `status:ready` rules when present, else conventions.
- **Label sync** (`templates/.github/workflows/labels.yml`): needs GitHub Actions and
  reads `.ailura/standards/labels.yml` by URL; merges overrides with
  `EndBug/label-sync@v2`, else labels are manual.
- **Standard sync** (`standard-sync.yml`, opt-in): needs `AILURA_SYNC_TOKEN`;
  `STANDARDS_REF` defaults to `latest-release`, and `STANDARDS_OPT_IN` lists installed
  optional artifacts only, so neither needs configuration for core-only sync; opens a
  draft pull request with reconciled drift reported, else copy with the adoption CLI.
- **CI/release templates** (opt-in) and **adoption CLI/installers**: need GitHub Actions
  (plus `AILURA_RELEASE_TOKEN` for release) or Python 3.12+/`uv`; neither is required to
  read or follow the guidance.

Facts that are easy to get wrong:

- **`contract.toml` is the source of truth.** Here, CI checks the templates against it; a
  disagreeing template is wrong. It is internal and never copied.
- **Label files are declarative too.** `.ailura/standards/labels.yml` is the
  canonical set; a repository's `.github/labels.yml` overrides it by name, and the labels
  workflow is what applies them. Editing a file changes no remote by itself.
- **`policy.yml` never runs code under review.** The action checks out the base branch,
  so nothing from the head reaches a runner holding a token.
- **`release.yml` is the only workflow that writes**, and the release files are the only
  ones a machine rewrites without a human-authored pull request.

## The canonical contract

[contract.toml](../.ailura/standards/contract.toml) defines the issue sections and type deltas, the
`complexity:*` policy, the PR sections and type deltas, the taxonomy between issue types,
PR title types, branch types and labels, and the AI-agent contract.

```sh
uv run python -m cli.contract.cli
```

### Contract validation

`cli.contract` checks templates, taxonomy, contract complexity
policy, and the gate inputs in `policy.yml` **in this source repository only**. When the
standard label file is present, it also checks label families and frozen label sets;
without the file, those checks are skipped. It cannot verify live issue labels, so
complexity readiness stays procedural. Adopters verify templates and policy inputs by
hand against their pinned revision, and remote labels against the merged label set.

Automated releases and deployment are independent opt-in choices for the target.

### Contract review criteria

An entry stays in `contract.toml` only with a named consumer. The inventory in
`cli/contract/inventory.py` is the record: every leaf path maps to what reads it,
and `cli.contract` fails both when the contract holds a path the inventory does
not declare and when the inventory declares a path the contract no longer holds.
Adding a field therefore starts by naming its consumer.

The kinds of consumer:

- **Checked**: `cli.contract` reads it: sections, order, required flags, labels,
  title prefixes, type descriptions, complexity policy, and taxonomy
  completeness.
- **Gate input**: `policy.yml` passes the same value to
  `ailuracollective/actions`, and `cli.contract` checks the two agree
  (`title-types`, `type-labels`, `approved-label`, and the template paths).
- **Procedural**: no workflow reads it, but a named reader does. The taxonomy
  mappings guide the title, branch and label a person or agent chooses;
  `agent_contract` is agent guidance. [enforcement.md](enforcement.md) lists
  these alongside the other procedural rules.
- **Metadata**: descriptions that document a section for template authors and
  reviewers. They are not rules; a template carries its own wording, and the two
  may differ.

Rules for a change:

- Add the consumer and the inventory entry in the same change as the contract
  entry; a field nobody reads is noise, not configuration.
- A value duplicated from another file is allowed only with a cross-check:
  complexity label descriptions against `labels.yml`, PR types against
  `policy.yml` `title-types`, issue type labels against `type-labels`, and
  `complexity.required_for` against `approved-label`.
- Remove the template field, validator use and inventory entry together.

### One type, one template, one title prefix

Every type in contract.toml has exactly one template, whose `title:` is the type token
plus a colon and one space.

| Type          | Template            | `title:`          | Extra sections                                     |
| ------------- | ------------------- | ----------------- | -------------------------------------------------- |
| `feat`        | `feat.yml`          | `"feat: "`        | —                                                  |
| `fix`         | `bug.yml`           | `"fix: "`         | Observed behavior, Expected behavior, Reproduction |
| `improvement` | `improvement.yml`   | `"improvement: "` | —                                                  |
| `chore`       | `maintenance.yml`   | `"chore: "`       | —                                                  |
| `test`        | `test.yml`          | `"test: "`        | —                                                  |
| `docs`        | `docs.yml`          | `"docs: "`        | —                                                  |
| `spike`       | `investigation.yml` | `"spike: "`       | Question, Deliverable                              |

Every template applies its `type:*` label; the mapping is in the issue-writing skill.

- **Some filenames do not match their type token.** The filename only drives chooser
  ordering; do not derive a type from it, and do not rename it.
- Every template applies `status:needs-review` itself, so an issue is never briefly
  unlabelled while waiting for the triage job.
- `chore`, `test` and `spike` share `type:task`; [background.md](background.md) explains
  why the label set is shaped this way.

## The vocabularies

Keeping these apart is the most common source of confusion here.

| Vocabulary            | Members                                                        |
| --------------------- | -------------------------------------------------------------- |
| Label family `type:*` | `bug`, `feature`, `improvement`, `task`, `documentation`       |
| Issue title types     | `feat`, `fix`, `improvement`, `chore`, `test`, `docs`, `spike` |
| PR title types        | the pull request template filenames                            |

`type:*` feeds the PR type-label gate; issue title types drive issue titles; PR title
types drive PR titles, branch names (minus `breaking-change`) and release tooling.

- `breaking-change` is a pull request title type and a commit marker only: not an issue
  type, not a branch type, and there is deliberately no `type:breaking-change` label.
- `type:` is **frozen at five**; [background.md](background.md) has the trade-off.

### `type-labels` and `title-types`

`title-types` feeds the title grammar and template resolution, `type-labels` feeds the
label check alone, and `title-types` defaults to `type-labels`. An adopting repository
declares both, plus the status names:

- `type-labels`: every `type:*` label.
- `title-types`: every pull request title type.
- `approved-label: status:ready`, `auto-label-name: status:needs-review`: exact remote
  names, because the separator is `:`. A migrating repository renames its remote labels;
  recreating them silently drops every existing association.

**The body template resolves from the title, not the label** ([why](background.md)). Each
check owns its failure: when the title type is not allowed, `pr-body-structure` reports
`skip` and names `pr-title-conventional` as the owner.

Workflows pin the action to a major tag, so a fix reaches adopters only when the tag
moves; [docs/enforcement.md](enforcement.md) defines the compatibility expectations and
the command that resolves what the tag currently points to.

## Divergences between copies

Copies drift in three layers, and the label check is where that shows;
[background.md](background.md) explains it. What differs between copies, before copying in
either direction:

- **Label file shape.** A bare sequence here; another repository may nest it under
  `labels:`. Both parse, so a mechanical copy changes the schema without failing. Port
  the target's header and reconciliation recipe.
- **Quote every color.** Unquoted hex resolves differently per tool and can reach the
  API as a number.
- **Field id casing and type.** Kebab-case here, snake_case elsewhere; only `textarea`
  here, other types are legitimate. The id is a URL fragment.
- **`blank_issues_enabled`.** `false` here; a per-repository choice.
- **Default pull request form.** Here it is inside the directory; others keep it beside
  it, or have none. The action defaults to the beside-the-directory path, so the inside
  layout must set `default-template`.

## The adoption manifest

[adoption.toml](../.ailura/standards/adoption.toml) is the record of every artifact an
adopting repository copies, and the only place that list is maintained. Each entry has a
mode:

| Mode         | Meaning                                                                 |
| ------------ | ----------------------------------------------------------------------- |
| `managed`    | the standard owns the file; a difference is overwritten                 |
| `reconciled` | copied once, then merged by hand; a difference is reported, not written |

`opt_in = true` artifacts (the skills, the `ci.yml`/`release.yml`/`standard-sync.yml`
workflows) are skipped unless `--opt-in NAME` selects them. `exclude` keeps a
per-repository file out of a directory artifact, such as `config.yml` and its
`blank_issues_enabled`.

```sh
uv run python -m cli.adoption.cli --list                 # what is shared
uv run python -m cli.adoption.cli ../my-repo --check     # drift, no writes
uv run python -m cli.adoption.cli ../my-repo --write     # apply
uv run python -m cli.adoption.cli ../my-repo --write --apply-reconciled
```

`SECURITY.md` is deliberately absent from the adoption manifest. It is a central
engineering reference for this repository, not a file that adopters are required to
create, copy, or reconcile. An adopting repository may keep its own `SECURITY.md` for
vulnerability disclosure or use another location for security documentation; this
standard does not replace or constrain that local policy.

The script never deletes: a file in the target the manifest does not name is left alone.
It copies from a local checkout, so the revision is whatever that checkout is at;
`--source` points it at another one and the report prints the source revision. `--check`
treats a missing file and a differing `managed` file as drift; a differing reconciled
file is reported because it is expected to differ (policy inputs, `AGENTS.md`, template
wording). `--diff` adds a unified diff, standard against installed, for every differing
file (truncated per file); it changes neither the writes nor the exit code.

### Syncing an adopter

[templates/.github/workflows/standard-sync.yml](../templates/.github/workflows/standard-sync.yml)
is the optional pull-model sync, installed as `.github/workflows/standard-sync.yml` with
`--opt-in standard-sync-workflow`. On a schedule (or manual dispatch) it checks out this
repository at `STANDARDS_REF`, runs the adoption CLI with `--write` in the adopter, and opens a draft
pull request with the literal copy. `STANDARDS_REF` is a repository variable (or a
workflow env value) that defaults to `latest-release`: the newest published release,
resolved at run time. Set it to a release tag or full commit SHA to pin, or to a branch
name to track a moving ref on purpose; `latest-release` fails when no release exists.
The pull request body records the resolved ref and commit. Reconciled files that differ
are listed in the pull request body with their diff and never overwritten. It needs its own
`AILURA_SYNC_TOKEN` (contents and pull-requests write): a pull request opened with
`GITHUB_TOKEN` does not trigger CI. The policy gate is written for human pull requests
and this one has no linked issue, so the adopter must exempt the `standards/sync` head
ref or merge with its automation bypass.

## Recipes

### Adding an issue type

1. Add it to contract.toml under `issue.types`, with `title_prefix`, `label`, `extra`.
2. Add a template with `title: "<type>: "`; the filename need not be the token.
3. Give it the common sections plus any type-specific sections.
4. Choose its label from `type:*`; never invent an undeclared one.
5. Add it to `taxonomy.issue_to_pr_title` and to the issue-writing skill's type table.
6. Update the invariant table above.
7. Run `uv run python -m cli.contract.cli`.

### Adding a pull request type

1. Add it to `pr.types`; if it has type-specific sections, add them under `[pr.extra]`
   keyed by the type.
2. Add `<type>.md`; the filename is the key the gate resolves.
3. Copy the common headings verbatim, adjusting only the type-specific sections.
4. Add it to `title-types` in `policy.yml`.
5. Add it to `pr_title_to_label` (`type:task` is the catch-all).
6. Add it to `pr_title_to_branch`; use an empty string when it is not a branch type.
7. Run `uv run python -m cli.contract.cli`.

### Labels

`.ailura/standards/labels.yml` is the canonical label set. An adopting
repository keeps optional `.github/labels.yml` overrides;
`templates/.github/workflows/labels.yml` merges both (the project entry wins by name)
and syncs them with `EndBug/label-sync@v2` using `delete-other-labels: true`.

Both workflows also run on pull requests that touch a label file, with the same
configuration and `dry-run: true`: the action prints the labels it would create, update
or delete and writes nothing, so an invalid or surprising change is visible before
merge. The write job runs on pushes, manual dispatch and, in adopters, a weekly
schedule: the standard set is read by URL, so a change made here reaches them only when
their workflow runs. This repository runs its own copy,
`.github/workflows/labels.yml`: it applies the local canonical file and runs on `main`
only when that file or the workflow changes, so it cannot re-trigger itself through
label events.

Label-related contract changes must be reflected in `contract.toml`, templates, docs,
validation, and `.ailura/standards/labels.yml` together. When renaming a label, keep
the old name in `aliases`; a single sync window cannot be assumed, and without the
alias the old label is deleted with its issue associations.

### Issue templates

- Top-level keys in order: `name`, `description`, `title`, `labels`, `body`.
- `title` is the bare prefix with a trailing space: `title: "feat: "`.
- Body order: the contract's common sections, then the type-specific ones.
- Field `id`s are kebab-case, unique, and URL fragments: renaming one breaks links.
- `description` says what to write, `placeholder` shows an example, `value` pre-fills.
- `config.yml` has no `contact_links` key: the schema rejects an empty list.

### Pull request templates

`.github/PULL_REQUEST_TEMPLATE/` holds one template per title type plus a default.

Body structure is on by default (`enable-body-structure` defaults to `true`): the gate
requires **every `##` heading of the template matching the title's type to appear in the
body**, resolved from the repository under review. These files make the gate mean the
same thing everywhere.

- **Structure is universal; commands are not.** `## Verification` asks for evidence;
  name only checks CI does not already run. Each adopter replaces it when wiring CI.
- **The required common headings appear in every file**: `## Summary`,
  `## Verification`. `## Risk / compatibility` is optional and appears only in
  `breaking-change.md`. Any heading present in more than one file is identical across
  them. A heading a template carries is required in the body even when contract.toml
  marks the section optional; leaving it out of the template is what makes it optional.
- **The issue reference has no heading.** The summary asks for `Closes #N` or
  `Refs #N`; only a closing keyword closes the issue.
- **Each pull request carries exactly one `type:*` label**, decided by the title type:
  `feat`, `fix` and `docs` have their own; the rest map to `type:task`;
  `breaking-change` maps to none. The mapping lives in contract.toml
  (`taxonomy.pr_title_to_label`), not in the templates, which carry no label.

Reconciling with a repository's own templates: merge near-duplicate headings, adopt a
unique section only when it describes a *type*, leave out one project's strategy, and
keep shared headings identical.

`## Verification` beats `## Test plan`, which invites commands CI already runs; perf's
`## Measurements` keeps the qualifier in the heading so an unmeasured change looks
incomplete.
