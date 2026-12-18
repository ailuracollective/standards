# Customizing the standard

How an adopting repository records that it deviates from the core
standard, and what each level of deviation costs.

## The problem

Nothing records which differences between copies are intentional, so
these cases look identical:

| What a repository did   | What it must also remember            | What goes wrong                        |
| ----------------------- | ------------------------------------- | -------------------------------------- |
| added `area:auth`       | nothing                               | looks like drift forever               |
| tuned a gate input      | the value in `policy.yml`, the reason | the reason is in no file anyone reads  |
| recolored a core label  | the reason                            | the value is visible, the why is not   |
| dropped `scope:testing` | whether that was a decision           | cannot be told from an incomplete copy |

## The answer: records next to the configuration

Label deviations live in `.github/labels.yml`, which the labels workflow reads:
adding, recoloring or dropping a label is configured there and applied on the next
sync. A standard label the file does not mention stays as the standard defines it.

Gate-input and adoption-file deviations are declared in
`.ailura/standards/overrides.toml`. Its schema is published in
`ailuracollective/standards` at `.ailura/standards/overrides.example.toml` as a
reference; it is not copied into repositories.

**`overrides.toml` declares; it does not configure. No workflow reads it, including
the gate.** A value written there changes nothing; the gate reads the repository's own
`policy.yml`. Keep this sentence through every future edit — the failure it prevents is
silent.

## Separate records, separate decisions

`.ailura/standards/manifest.toml` records desired source, project, module, and capability
choices; it is not a customization record. `.ailura/standards/manifest.lock` records the
future CLI's completed source resolution, not a deviation, check result, or remote label
state. See [the adoption file contracts](adoption-manifest.md).

Neither adoption file changes the override rules below or duplicates label definitions.
Labels are declared in `.ailura/standards/labels.yml` and optional
`.github/labels.yml`; the labels workflow syncs them. Checking adoption files or editing
`overrides.toml` does not regenerate or modify the lock.

## The deviation levels

| Level | Deviation                                                                         | Process                                             |
| ----- | --------------------------------------------------------------------------------- | --------------------------------------------------- |
| 0     | none — an exact copy                                                              | nothing to declare                                  |
| 1     | a label in a family the core does not use                                         | no approval                                         |
| 2     | a core label's `color`/`description`, or a gate input's value                     | labels: edit `labels.yml`; inputs: declare a reason |
| 3     | dropping a core label, changing an input's set, changing an adoption file's shape | issue here first; `issue:` records which one        |

- A label deviation is configured in `.github/labels.yml`; a gate-input deviation is
  configured in `policy.yml` and declared in `overrides.toml`.
- Level 1 needs no approval because level 2 does not either; a policy
  with an approval step at the bottom is one nobody follows.
- Reserved are the core families — `type:`, `status:`, `complexity:`,
  `scope:`, `priority:`, `ai:`, `release:` — not a closed list of new
  ones.
- `type:` is frozen at five. A project-specific type is an existing
  `type:*` label plus an entry in `.github/labels.yml`.
- `complexity:` is canonical at four members: `low`, `medium`, `high`, and
  `unknown`. A project-specific complexity scheme is a level-3 deviation; do
  not add or replace canonical `complexity:*` labels as project labels.
- Every core description begins with the `[Ailura]` prefix, followed by one
  space; that marker is what tells a standard label apart from a repository's
  own. A project `description` override replaces the whole string, so it keeps
  the prefix.
- `reason` is **required** wherever a deviation is recorded in `overrides.toml`.
  It is what separates a decision from rot.

## What a checker must be able to answer

The checker belongs to another project; the schema is its public
interface. It must answer:

- Does every label named in a gate input resolve against the declared label set?
- Is every gate-input difference from the core declared in this file?
- Does every level-3 deviation carry the issue that approved it?

And it must **not** report a missing file, or a missing optional
field, as a defect. Absence means "no deviations" by assumption. A
checker that flags absence trains every repository to create an empty
file, which is indistinguishable from a customized one at a glance.
