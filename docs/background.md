# Background

Why the standard is shaped this way. The rules are in
[.ailura/agents/organization-conventions.md](../.ailura/agents/organization-conventions.md); the file
map and the per-artifact rules are in [architecture.md](architecture.md). Neither carries
the reasoning: it lives here.

## Copies are declarations; the gate is installed

An adopting repository copies `CONTRACT.yml`, `ISSUE_STANDARD.md`, the templates,
the `CODEOWNERS` structure and label vocabulary. None of them checks anything: they describe a
shape. The source validator is deliberately not copied.

Enforcement is the repository's own `.github/workflows/policy.yml` and the
`ailuracollective/actions` workflows it calls. With no workflow there is no gate, and
nothing reports the absence.

The split is a trade. Copied files stay portable: no runner, no token, no per-repository
copy of the checker, and nothing that fails for a reason the reader cannot see. The price
is that an uninstalled or outdated gate looks exactly like a satisfied one, so
"configured" and "enforced" are separate questions with separate answers.

## Nothing propagates, so copies drift

There is no sync job and no adopter registry. A registry would go stale, and a stale list
reads as authoritative, so the repository itself is the record of what it contains.

Three layers drift independently:

| Layer                    | What it is                      | How it goes stale                        |
| ------------------------ | ------------------------------- | ---------------------------------------- |
| The remote label set     | what GitHub actually has        | a label renamed or deleted by hand       |
| The manifest file        | the reviewed record             | edited here, never copied out            |
| The gate's `type-labels` | what the check compares against | a rename, or a scheme replaced wholesale |

All three must agree for a label check to be passable. The remote set and the manifest
drift silently; the gate's input turns any disagreement into a check nobody can pass,
which reads as the contributor's mistake. Reconcile them in one change, against the
remote.

## Why `type:` is frozen at five

Every change to a gate input or a label family is a change in each adopting repository, by
hand, in repositories this one cannot see. Nothing forbids growing `type:`; the cost does.
The five members separate what the standard distinguishes, and a project-specific type is
an existing `type:*` label plus an `extensions` entry.

## Why several issue types share `type:task`

GitHub drops a label that does not exist **without an error**, so every `labels:` value a
template names must exist in the remote label vocabulary. `chore` and `test` have no label of their own:
`test` names a scope (`scope:testing`), and a scope is not a type. `spike` shares the label
too, and is the weakest of the three mappings — the first to revisit if the family grows.

Giving each its own label would add three labels to every adopting manifest, for types
that describe the work rather than the code.

## Why the body template resolves from the title

A label name is not a title type: `type:bug` cannot be matched against `fix: ...`. So one
input cannot feed both checks, and `ailuracollective/actions` separates them:
`type-labels` feeds the label check, `title-types` feeds the title grammar and the body
template.

Each check owns its own failure. When the title type is not allowed, the body check
reports `skip` and names the title check as the owner, so a red result points at one rule.

## Why the action is pinned to a tag

Adopting workflows call `ailuracollective/actions/pull-request@v2`, which resolves the tag,
not `main`. A fix reaches adopters only when the tag moves. That is deliberate: an action
that changed under a repository would break it for no change of its own. The release-please
schema is pinned to a tag for that reason.
