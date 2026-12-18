# Organization conventions

Mandatory for every repository in `ailuracollective`. Its `AGENTS.md` links here
for the shared rules.

These rules are shared across repositories. A repository's language, layout, build and
test commands belong in its `AGENTS.md`; a departure from a rule below is recorded there
with its reason. An exception nobody wrote down is not an exception.

## Labels

- Every label is `family:name`: a single `:` separates the family from the
  member. A `/` in a label name is a leftover from the retired separator and is
  a defect, not a customization.
- The families: `type:`, `status:`, `complexity:`, `scope:`, `priority:`,
  `ai:`, and `release:`.
- `type:` is frozen at five members. A repository-specific concern uses an
  existing `type:*` label; it does not add a `type:*` label.
- `complexity:` is canonical at four members: `complexity:low`,
  `complexity:medium`, `complexity:high`, and `complexity:unknown`. An issue
  carries at most one complexity label. `status:ready` requires exactly one
  complexity label; `complexity:unknown` is a valid classification while evidence
  is insufficient. Change the complexity label when evidence changes.
- `priority:` is canonical at four members: `priority:critical`, `priority:high`,
  `priority:medium`, and `priority:low`. It is an urgency axis, independent of
  `complexity:`; an issue carries at most one priority label.
- `ai:` is the automated-execution lane, not a human status. `ai:trigger` starts a
  run; the other members are the run's states, applied and advanced by the
  automation alone. An issue carries at most one `ai:` label at a time.
- Name only labels declared in the repository's label vocabulary. GitHub drops an
  unknown label silently, without an error.

## Customization

A repository may add its own labels in `.github/labels.yml`. The organization's labels
are always part of the configuration; the file adds to them.
