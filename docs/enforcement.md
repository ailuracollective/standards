# Enforcement

CODEOWNERS, branch protection, and how to tell whether a rule is enforced — here or in
any repository. Configured and enforced are different questions, and the second changes
per repository and per branch without a file being edited.

## Where enforcement lives

The artifacts are declarative, and the source validator is not copied. Enforcement is the
installed `.github/workflows/policy.yml` and the `ailuracollective/actions` workflows it
calls: no workflow, no gate. [background.md](background.md) explains the split and what it
costs.

## Is the gate you run current?

Adopting workflows use `ailuracollective/actions/pull-request@v2`, a tag, not `main`. A
fix reaches a repository only when the tag moves:

```sh
gh api /repos/ailuracollective/actions/git/refs/tags/v2 --jq '.object.sha'
gh api /repos/ailuracollective/actions/commits/main --jq .sha   # equal means the tag is current
```

Different SHAs mean adopters run older code than `main`, and the difference is invisible
in their own repository.

## CODEOWNERS

`.github/CODEOWNERS` assigns every path to `@SiddharthaGF`, the only collaborator with
write access: the catch-all is `* @SiddharthaGF`, and the narrower patterns repeat that
owner so each path's intent is documented. It is this repository's own file, not part of
the shared standard. Adding a second owner means adding a pattern for that path: the
**last** matching pattern wins and *replaces* the catch-all owners, because rules are
not cumulative.

The catch-all (`*`) is load-bearing. It is the only owner of `README.md`,
`CONTRIBUTING.md`, `LICENSE`, `CHANGELOG.md`, `policy.yml` and the lint files, and an
unowned path skips the code-owner gate. `a label file path @alice` *replaces*
`@SiddharthaGF` on that path; ownership is never additive.

GitHub silently skips a line it cannot parse and an owner without write access.
CODEOWNERS binds only through branch protection or rulesets.

## This repository's protection

`main` carries:

| Setting                                    | Value     |
| ------------------------------------------ | --------- |
| `require_code_owner_reviews`               | true      |
| `required_approving_review_count`          | 1         |
| `dismiss_stale_reviews`                    | true      |
| `require_last_push_approval`               | true      |
| `required_conversation_resolution`         | true      |
| `allow_force_pushes` / `allow_deletions`   | false     |
| `enforce_admins`                           | **false** |

**`enforce_admins: false` governs every row**: the single admin can bypass all of it.
It is off because of a deadlock — the only code owner is the only writer, and GitHub
forbids approving your own pull request — and for the same reason the policy job is not
a required check.

Two silent API traps: the field is `require_code_owner_reviews` (**plural**), and the
`PUT` must send `required_status_checks` and `restrictions` as `null` or nothing
applies. Always read back:

```sh
gh api /repos/ailuracollective/standards/branches/main/protection \
  --jq '.required_pull_request_reviews.require_code_owner_reviews'   # must be true
```

**Configured is not proven.** A test pull request shows `REVIEW_REQUIRED`/`BLOCKED`,
which a plain one-approval rule also shows. Proving it takes one step: give write access
to a second person, then set `enforce_admins` to true. Until then, CODEOWNERS owns
itself, so a pull request cannot remove the review it needs; and nobody pushes to `main`
even though they could.

## Complexity classification enforcement

- **Static (source only):** `scripts/validate_contract.py` checks contract complexity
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

## Priority and ai labels

- **`priority:`** is a convention, not a gate: no workflow reads it and nothing rejects
  an issue carrying two. A reviewer is the only enforcement.
- **`ai:`** is owned by the automation that runs the lane. No workflow here applies or
  advances it, so a missing label does not mean no automated work.

Both are human-kept labels, unlike `type:` and `status:ready`, which the gate does read.

## How to tell, for any repository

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
