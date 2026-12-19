# Contract

The canonical contract and its vocabulary. Part of
[architecture.md](architecture.md).

## The canonical contract

[contract.toml](../.ailura/standards/contract.toml) defines the issue sections and type deltas, the
`complexity:*` policy, the PR sections and type deltas, the taxonomy between issue types,
PR title types, branch types and labels, and the AI-agent contract.

```sh
uv run python -m cli.contract.cli
```

### Contract validation

`cli.contract` checks templates, taxonomy, contract complexity
policy, gate inputs in `policy.yml`, and the agent skills' format **in this source
repository only**. When the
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
  unlabelled while waiting for the triage job; triage repeats it as a backstop for issues
  opened without a template.
- `chore`, `test` and `spike` share `type:task`; [background.md](background.md) explains
  why the label set is shaped this way.

## The vocabularies

Keeping these apart is the most common source of confusion here.

| Vocabulary            | Members                                                        |
| --------------------- | -------------------------------------------------------------- |
| Label family `type:*` | `bug`, `feature`, `improvement`, `task`, `documentation`       |
| Issue title types     | `feat`, `fix`, `improvement`, `chore`, `test`, `docs`, `spike` |
| PR title types        | the pull request template filenames, minus the default form    |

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

Workflows pin the action to a full commit SHA, so a fix reaches adopters only when the
pin moves deliberately; [docs/enforcement.md](enforcement.md) defines the compatibility
expectations and how to resolve and update the pin.
