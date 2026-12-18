# Background

Why the standard is shaped this way. The shared rules live in
[AGENTS.template.md](../AGENTS.template.md) and
[.ailura/standards/labels.yml](../.ailura/standards/labels.yml); the file map and the
per-artifact rules are in [architecture.md](architecture.md). Neither carries the
reasoning: it lives here.

## Copies are declarations; the gate is installed

An adopting repository copies the templates; the label vocabulary is read from the
origin by URL. The contract stays in the origin. None of the copied
files checks anything: they describe a shape. The source validator is deliberately not
copied.

Enforcement is the repository's own `.github/workflows/policy.yml` and the
`ailuracollective/actions` workflows it calls. With no workflow there is no gate, and
nothing reports the absence.

The split is a trade. Copied files stay portable: no runner, no token, no per-repository
copy of the checker, and nothing that fails for a reason the reader cannot see. The price
is that an uninstalled or outdated gate looks exactly like a satisfied one, so
"configured" and "enforced" are separate questions with separate answers.

## Nothing propagates, so copies drift

There is no sync job for the standard itself and no adopter registry. A registry would
go stale, and a stale list reads as authoritative, so the repository itself is the
record of what it contains. The adoption manifest records what must be copied: an
adopter runs the adoption CLI from a checkout, or installs the optional sync workflow that
opens a pull request with the literal copy. The origin pushes nothing.

Three layers drift independently:

| Layer                    | What it is                              | How it goes stale                        |
| ------------------------ | --------------------------------------- | ---------------------------------------- |
| The declared label set   | the standard file plus the project file | a file edited without running the sync   |
| The remote label set     | what GitHub actually has                | a label renamed or deleted by hand       |
| The gate's `type-labels` | what the check compares against         | a rename, or a scheme replaced wholesale |

All three must agree for a label check to be passable. The labels workflow reconciles
the first two: it merges the standard with the repository's `.github/labels.yml` and
applies the result with `EndBug/label-sync@v2`. The gate's input is separate; a rename
there still turns any disagreement into a check nobody can pass, which reads as the
contributor's mistake.

The workflow is a template for adopters. The origin also runs a copy
(`.github/workflows/labels.yml`), but only on pushes to `main` that touch the label
files, so applying labels cannot re-trigger it through label events.

## Why `type:` is frozen at five

Every change to a gate input is still a change in each adopting repository, by hand, in
repositories this one cannot see; a label change reaches them only when their labels
workflow runs. Nothing forbids growing `type:`; the cost does.
The five members separate what the standard distinguishes, and a project-specific type is
an existing `type:*` label plus an entry in `.github/labels.yml`.

## Why several issue types share `type:task`

GitHub drops a label that does not exist **without an error**, so every `labels:` value a
template names must exist in the remote label vocabulary. `chore` and `test` have no label of their own:
`test` describes the work, not a new type. `spike` shares the label too, and is the
weakest of the three mappings — the first to revisit if the family grows.

Giving each its own label would add three labels to every adopting repository, for types
that describe the work rather than the code.

## Why the body template resolves from the title

A label name is not a title type: `type:bug` cannot be matched against `fix: ...`. So one
input cannot feed both checks, and `ailuracollective/actions` separates them:
`type-labels` feeds the label check, `title-types` feeds the title grammar and the body
template.

Each check owns its own failure. When the title type is not allowed, the body check
reports `skip` and names the title check as the owner, so a red result points at one rule.

## Why guidance is not part of the standard

The standard is what a repository copies and what a gate can check. Guidance is advice:
how to word a README, when to split a file, how to keep context small. It changes faster
than the contract and is never enforceable, so copying it into every adopter would add
text that no check holds them to and that drifts silently.

Keeping it in the origin, under `todo/` and referenced from the templates and docs, gives
every project one current copy. The cost is the same as the labels: an offline reader
cannot follow the URL. Because the advice is supplemental and never contract, nothing
required becomes unavailable with it.

## Why the action is pinned to a tag

Adopting workflows call `ailuracollective/actions/pull-request@v2`, which resolves the tag,
not `main`. A fix reaches adopters only when the tag moves. That is deliberate: an action
that changed under a repository would break it for no change of its own. The release-please
schema is pinned to a tag for that reason.

The tag is a major version, so it is also a compatibility claim, and the revision behind
it moves without a commit here. What `v2` promises, how a new major is selected, and how a
regression is rolled back: [enforcement.md](enforcement.md).
