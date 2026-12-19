# Recipes

How to extend the standard. Part of
[architecture.md](architecture.md).

## Recipes

### Adding an issue type

1. Add it to contract.toml under `issue.types`, with `title_prefix`, `label`, `extra`.
2. Add a template with `title: "<type>: "`; the filename need not be the token.
3. Give it the common sections plus any type-specific sections.
4. Choose its label from `type:*`; never invent an undeclared one.
5. Add it to `taxonomy.issue_to_pr_title` and to the issue-writing skill's type table.
6. Update the invariant table in [contract.md](contract.md).
7. Run `uv run python -m cli.contract.cli`.

### Adding a pull request type

1. Add it to `pr.types`; if it has type-specific sections, add them under `[pr.extra]`
   keyed by the type.
2. Add `<type>.md`; the filename is the key the gate resolves.
3. Copy the common headings verbatim, adjusting only the type-specific sections.
4. Add it to `title-types` in `policy.yml`.
5. Add it to `pr_title_to_label` (`type:task` is the catch-all; `breaking-change` maps
   to none).
6. Add it to `pr_title_to_branch`; use an empty string when it is not a branch type.
7. Run `uv run python -m cli.contract.cli`.

### Labels

`.ailura/standards/labels.yml` is the canonical label set. An adopting
repository keeps optional `.github/labels.yml` overrides;
`templates/.github/workflows/labels.yml` merges both (the project entry wins by name)
and syncs them with `EndBug/label-sync` (pinned by commit) using `delete-other-labels: true`.

Both workflows also run on pull requests that touch a label file, with the same
configuration and `dry-run: true`: the action prints the labels it would create, update
or delete and writes nothing, so an invalid or surprising change is visible before
merge. The write job runs on pushes, manual dispatch and, in adopters, a weekly
schedule: the standard set is read by URL, so a change made here reaches them only when
their workflow runs. This repository runs its own copy,
`.github/workflows/labels.yml`: `validate` on pull requests, and `sync` on `main` only
when that file or the workflow changes, so it cannot re-trigger itself through label
events.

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

Body structure is the action's default (`enable-body-structure` is not set here): the
gate requires **every `##` heading of the template matching the title's type to appear in
the body**, resolved from the repository under review. These files make the gate mean the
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
