# Enforcement

Branch protection, required checks, and how to tell whether a rule is enforced — here
or in any repository. Configured and enforced are different questions, and the second
changes per repository and per branch without a file being edited.

## Where enforcement lives

The artifacts are declarative, and the source validator is not copied. Enforcement is the
installed `.github/workflows/policy.yml` and the `ailuracollective/actions` workflows it
calls: no workflow, no gate. [background.md](background.md) explains the split and what it
costs.

This repository's own settings are read with the commands below; no snapshot is kept
here, because it would go stale.

## Contract rules and their owners

- **`cli.contract`**: every rule checkable from local files: sections, order and required
  flags; type prefixes and template labels; one PR template per type; taxonomy
  consistency; label vocabulary; complexity labels; and the `policy.yml` inputs.
- **Installed `policy.yml` and `ailuracollective/actions`**: title grammar, `type:*`
  label, PR body headings, and the `status:ready` requirement at pull-request time.
- **Procedural**: exactly one complexity on a live issue, the branch type, the PR type an
  author chooses, and the agent contract; no workflow reads them.
- **Adopter-side**: remote labels, live issue labels, branch protection and required
  checks; never verifiable from this repository.

## Workflow configuration

`check-jsonschema` validates GitHub's workflow schema and `actionlint` checks
expressions, the job graph, runner labels and shell snippets.
`cli.workflows` covers the repository invariants neither can see: a
`timeout-minutes` on every job that runs steps, `persist-credentials: false` on every
checkout, top-level `permissions`, no action pinned to the moving `main`/`master`, and
local action or reusable-workflow references that exist. `cli/tests/test_validate_workflows.py`
holds one test per check, and the validator runs on `.github/workflows/` and
`templates/.github/workflows/` alike.

## Label configuration

A pull request that touches a label file reports a `Validate labels` check: the labels
workflow merges the configuration and runs `EndBug/label-sync` with `dry-run: true`,
printing the labels it would create, update or delete without writing any. Like every
check, it blocks a merge only where the repository's ruleset lists it as required; the
sync job itself runs on push to `main`.

## Is the gate you run current?

Adopting workflows use `ailuracollective/actions/pull-request@v2`, a tag, not `main`. A
fix reaches a repository only when the tag moves:

```sh
gh api /repos/ailuracollective/actions/commits/v2 --jq .sha
gh api /repos/ailuracollective/actions/commits/main --jq .sha   # equal means the tag is current
```

Different SHAs mean adopters run older code than `main`, and the difference is invisible
in their own repository.

## Complexity classification enforcement

- **Static (source only):** `cli.contract` checks contract complexity
  labels and readiness rules, template coverage, and the default PR form's headings.
  When the standard label file is present, it also checks label families and frozen
  `type:*`/`priority:*` sets; without the file, those checks are skipped. Here, CI runs
  it on pull requests.
- **Not enforced by workflow:** nothing enforces at-most-one complexity label or
  exactly-one for `status:ready` on live issues. Triage only applies
  `status:needs-review` on `issues.opened`.
- **Pull request boundary:** the policy requires the linked issue to carry
  `status:ready`, not that its complexity label is correct.

Maintainers set the label during triage and before `status:ready`. On adoption, audit
existing remote issues, especially `status:ready`, and reconcile by hand. Any
repository-specific automation is a local deviation, not part of the shared standard.

## Priority labels

**`priority:`** is a convention, not a gate: no workflow reads it and nothing rejects an
issue carrying two. A reviewer is the only enforcement. It is a human-kept label, unlike
`type:` and `status:ready`, which the gate does read.

## How to tell, for any repository

Two silent API traps: the field is `require_code_owner_reviews` (**plural**), and a
protection `PUT` must send `required_status_checks` and `restrictions` as `null` or
nothing applies. Always read back.

Check **both** APIs:

```sh
# classic branch protection — 404 means "no classic protection", NOT "unprotected"
gh api /repos/OWNER/REPO/branches/BRANCH/protection --jq '.required_status_checks'

# rulesets — a separate API, and the one people forget
gh api /repos/OWNER/REPO/rulesets --jq '.[] | "\(.id) \(.name) \(.enforcement)"'
for id in $(gh api /repos/OWNER/REPO/rulesets --jq '.[].id'); do
  gh api /repos/OWNER/REPO/rulesets/$id --jq \
    '.rules[] | select(.type=="required_status_checks") | .parameters.required_status_checks[].context'
done

# what the workflows actually report
gh pr view N --repo OWNER/REPO --json statusCheckRollup \
  --jq '.statusCheckRollup[].name' | sort -u
```

Reading a 404 as "unprotected" when the branch moved to a ruleset has already produced a
confident, wrong claim here. Compare required contexts with reported ones:

| Required contexts                      | Meaning                                                          |
| -------------------------------------- | ---------------------------------------------------------------- |
| the policy job is **not** among them   | it annotates and is ignored                                      |
| it is there under a **different name** | unmergeable for anyone who cannot bypass protection              |
| a context **no workflow reports**      | the same, and invisible until someone without admin rights tries |

A required context is a literal string. Bypass permission hides both failures until it is
removed. Never call a rule binding without reading these for that repository and branch.
