# Architecture

Where everything lives and how to extend the standard. `AGENTS.md` holds the invariants;
this file holds the reference. Why it is shaped this way: [background.md](background.md).

## What this repository is

The origin of the GitHub issue and pull request standards shared across
`ailuracollective`. There is no application code or build; validation and unit tests are
source-only Python.

| File                                                           | Owns                                           | Read by                                                                |
| -------------------------------------------------------------- | ---------------------------------------------- | ---------------------------------------------------------------------- |
| `.ailura/standards/contract.toml`                              | the canonical issue and PR contract            | humans, agents, and CI (`scripts/validate_contract.py`)                |
| `.github/ISSUE_TEMPLATE/*.yml`                                 | the forms in the issue chooser                 | GitHub                                                                 |
| `.github/PULL_REQUEST_TEMPLATE/*.md`                           | the form per pull request type                 | GitHub                                                                 |
| `.github/CODEOWNERS`                                           | who reviews a change                           | GitHub, via branch protection                                          |
| `.ailura/standards/labels.yml`                                 | the canonical label set                        | `scripts/validate_contract.py`; the labels workflow in adopters        |
| `scripts/validate_contract.py`                                 | contract drift detection                       | GitHub Actions, on every pull request                                  |
| `docs/adoption-manifest.md`                                    | manifest and minimal lock contract definitions | humans and future adoption tooling                                     |
| `.ailura/standards/overrides.example.toml`                     | the reference shape of a customization record  | readers in the origin; it is not copied                                |
| `.github/workflows/policy.yml`                                 | the standard applied to this repository        | GitHub Actions, on every non-draft pull request and every opened issue |
| `.github/workflows/ci.yml`                                     | lint and format checks                         | GitHub Actions, on every pull request that is not a draft              |
| `.github/workflows/release.yml`                                | when a release is cut                          | GitHub Actions, on every push to `main`                                |
| `release-please-config.json` + `.release-please-manifest.json` | the release type, and the current version      | release-please                                                         |
| `.agents/skills/*/SKILL.md`                                    | opt-in agent procedures                        | agents that load them                                                  |
| `.coderabbit.yaml`                                             | the advisory review bot                        | CodeRabbit                                                             |

An adopting repository copies the issue and pull request templates,
`.ailura/agents/organization-conventions.md`, and `policy.yml` (inputs reconciled), and
installs `templates/AGENTS.md` as its root `AGENTS.md`. `contract.toml` stays here: it is
internal to the standards source, and pull-request validation runs in the installed
`ailuracollective/actions` workflow, not from a copy in the target.

Agent skills are opt-in: copy `.agents/skills/<name>/SKILL.md` by hand when the
destination's agent supports project-local skills
([docs/writing-skills.md](writing-skills.md)). Labels are different:
`.ailura/standards/labels.yml` stays here and the labels workflow reads it by URL; an
adopting repository keeps only its optional `.github/labels.yml` overrides.

The validator is internal and not copied; `ci.yml`, `release.yml`, the release files,
`.coderabbit.yaml` and `.github/CODEOWNERS` serve this repository only. CODEOWNERS is
optional and repository-specific. `templates/` holds adoption skeletons: `AGENTS.md`,
`ci.yml`, `release.yml`, `labels.yml`. Copies are declarative: enforcement is the
installed `policy.yml`, the labels workflow, and the actions they call.

"Here" means this repository. "An adopting repository" means any repository that copied
these files — there may be none, one, or many. No adopter list is kept, on purpose; a
stale list reads as authoritative. docs/enforcement.md carries the method for checking
one repository.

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
uv run python scripts/validate_contract.py
```

### Contract validation

`scripts/validate_contract.py` checks templates, taxonomy, and contract complexity
policy **in this source repository only**. When the standard label file is present, it
also checks label families and frozen label sets; without the file, those checks are
skipped. It cannot verify live issue labels, so complexity readiness stays procedural.
Adopters verify templates and policy inputs by hand against their pinned revision, and
remote labels against the merged label set.

Automated releases and deployment are independent opt-in choices for the target.

### One type, one template, one title prefix

Every type in contract.toml has exactly one template, whose `title:` is the type token
plus a colon and one space.

| Type          | Template            | `title:`          | `labels:` (+ `status:needs-review`) | Extra sections                                     |
| ------------- | ------------------- | ----------------- | ----------------------------------- | -------------------------------------------------- |
| `feat`        | `feat.yml`          | `"feat: "`        | `type:feature`                      | —                                                  |
| `fix`         | `bug.yml`           | `"fix: "`         | `type:bug`                          | Observed behavior, Expected behavior, Reproduction |
| `improvement` | `improvement.yml`   | `"improvement: "` | `type:improvement`                  | —                                                  |
| `chore`       | `maintenance.yml`   | `"chore: "`       | `type:task`                         | —                                                  |
| `test`        | `test.yml`          | `"test: "`        | `type:task`                         | —                                                  |
| `docs`        | `docs.yml`          | `"docs: "`        | `type:documentation`                | —                                                  |
| `spike`       | `investigation.yml` | `"spike: "`       | `type:task`                         | Question, Deliverable                              |

- **Some filenames do not match their type token.** The filename only drives chooser
  ordering; do not derive a type from it, and do not rename it.
- Every template applies `status:needs-review` itself, so an issue is never briefly
  unlabelled while waiting for the triage job.
- `chore`, `test` and `spike` share `type:task`; [background.md](background.md) explains
  why the label set is shaped this way.

## The vocabularies

Keeping these apart is the most common source of confusion here.

| Vocabulary            | Members                                                           | Where it applies                                                   |
| --------------------- | ----------------------------------------------------------------- | ------------------------------------------------------------------ |
| Label family `type:*` | `bug`, `feature`, `improvement`, `task`, `documentation`          | the PR type-label gate                                             |
| Issue title types     | `feat`, `fix`, `improvement`, `chore`, `test`, `docs`, `spike`    | this standard and the issue chooser                                |
| PR title types        | the pull request template filenames                               | PR titles, release tooling; branch names (minus `breaking-change`) |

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

Workflows pin the action to a tag, so a fix reaches adopters only when the tag moves;
[docs/enforcement.md](enforcement.md) has the command that tells whether it has.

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

## Recipes

### Adding an issue type

1. Add it to contract.toml under `issue.types`, with `title_prefix`, `label`, `extra`.
2. Add a template with `title: "<type>: "`; the filename need not be the token.
3. Give it the common sections plus any type-specific sections.
4. Choose its label from `type:*`; never invent an undeclared one.
5. Update the invariant table above.
6. Run `uv run python scripts/validate_contract.py`.

### Adding a pull request type

1. Add it to `pr.types`; if it has type-specific sections, add them under
   `[pr.extra.<type>]`.
2. Add `<type>.md`; the filename is the key the gate resolves.
3. Copy the common headings verbatim, adjusting only the type-specific sections.
4. Add it to `pr_title_to_label` (`type:task` is the catch-all).
5. Add it to `pr_title_to_branch`; leave it null when it is not a branch type.
6. Run `uv run python scripts/validate_contract.py`.

### Labels

`.ailura/standards/labels.yml` is the canonical label set. An adopting
repository keeps optional `.github/labels.yml` overrides;
`templates/.github/workflows/labels.yml` merges both (the project entry wins by name)
and syncs them with `EndBug/label-sync@v2` using `delete-other-labels: true`. The
workflow is not installed in this repository: this repository is the source of the
labels, so running it here would sync its own output back into itself.

Label-related contract changes must be reflected in `contract.toml`, templates, docs,
validation, and `.ailura/standards/labels.yml` together. When renaming a label, add the old name to
`aliases` for one sync; otherwise the old label is deleted and its issue associations
are lost.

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
- **The required common headings appear in every file**: `## Linked issue`,
  `## Summary`, `## Changes`, `## Verification`. `## Risk / compatibility` and
  `## Migration` are optional and appear only where they apply. Any heading present in
  more than one file is identical across them. A heading a template carries is required
  in the body even when contract.toml marks the section optional; leaving it out of the
  template is what makes it optional.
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
