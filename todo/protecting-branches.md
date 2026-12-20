# Protecting branches

How to lock the branches a repository releases from. Protection is two layers: repository
settings decide how a pull request merges, and rulesets decide what may touch the refs.
Configure both with `gh api`; the UI hides options and the two layers drift apart.

## Rules

Ordered from the refs inward:

- Protect the default branch and every version branch with the same ruleset: include
  `~DEFAULT_BRANCH` and `refs/heads/v*` (narrow to `refs/heads/v[0-9]*` if other branches
  start with `v`).
- Allow no direct push: every change lands through a pull request.
- Block force pushes and deletion of the protected refs.
- Allow squash merges only, so the protected history stays linear and one commit per
  pull request.
- Require one approval. The count is per repository; one from an owner or admin is the
  common default. The ruleset cannot require a role as reviewer: to require the owner of
  the changed files, use `CODEOWNERS` with `require_code_owner_review`.
- Require a new approval after every push: dismiss stale reviews on push and require the
  last push to be approved by someone other than its author.
- Require all conversations to be resolved.
- Require the branch to be up to date before merging, and enable the Update branch button
  so the author can bring it up to date without a force push.
- Require the repository's minimum checks before merging (see
  [Required checks](#required-checks)).
- Leave `bypass_actors` empty: nobody, admins included, skips the ruleset.
- Delete the head branch after the merge.

A repository admin can still edit or disable a repository ruleset. When the rule must bind
them too, put the ruleset at organization level.

## Required checks

Each repository keeps its own minimum list; a short list is easier to keep true than a
long one.

- Require at least the secret scan and the CI validation. In this standard those are
  `Prepare / Prepare` and the CI jobs (`Lint and format`, plus tests where they exist).
- Copy the exact context from a completed run:
  `gh api repos/{owner}/{repo}/commits/<sha>/check-runs --jq '.check_runs[].name'`.
- Require jobs, not workflows: a job skipped by a condition reports success and does not
  block the merge, while a workflow skipped by path or branch filtering stays pending
  and blocks it.
- Keep the list in sync with the workflows: a renamed or removed job leaves a required
  check that never reports.
- Include a check only when it gates the merge; `Changed files` and other plumbing are
  not gates.

## Repository settings

```sh
gh api -X PATCH repos/{owner}/{repo} \
  -F allow_squash_merge=true -F allow_merge_commit=false -F allow_rebase_merge=false \
  -F allow_update_branch=true -F delete_branch_on_merge=true
```

`allow_update_branch` is the Update branch button, `delete_branch_on_merge` removes the
head branch, and the merge flags leave squash as the only method.

## Ruleset

```sh
gh api -X POST repos/{owner}/{repo}/rulesets --input - <<'JSON'
{
  "name": "protected-branches",
  "target": "branch",
  "enforcement": "active",
  "bypass_actors": [],
  "conditions": {
    "ref_name": {
      "include": ["~DEFAULT_BRANCH", "refs/heads/v*"],
      "exclude": []
    }
  },
  "rules": [
    { "type": "deletion" },
    { "type": "non_fast_forward" },
    {
      "type": "pull_request",
      "parameters": {
        "required_approving_review_count": 1,
        "dismiss_stale_reviews_on_push": true,
        "require_code_owner_review": true,
        "require_last_push_approval": true,
        "required_review_thread_resolution": true,
        "allowed_merge_methods": ["squash"]
      }
    },
    {
      "type": "required_status_checks",
      "parameters": {
        "strict_required_status_checks_policy": true,
        "required_status_checks": [
          { "context": "<secret scan job>" },
          { "context": "<CI validation job>" }
        ]
      }
    }
  ]
}
JSON
```

`strict_required_status_checks_policy` is what enforces "up to date", and it needs at
least one required check. A job skipped by a condition reports success; a workflow
skipped by path or branch filtering stays pending and blocks the merge.

Read back both APIs after writing: [docs/enforcement.md](../docs/enforcement.md#how-to-tell-for-any-repository)
has the commands, the classic-protection 404 trap and the required-context comparison.
Check that `bypass_actors` is `[]` and that the merge settings match.

## Do not

- Leave an admin or `RepositoryRole` bypass "for emergencies": it exempts every push that
  role makes.
- Protect only `main`: a version branch is released from too.
- Rely on the default `allowed_merge_methods`: it includes merge commits and rebase.
- Require every job: require what gates the merge.
- Require a workflow that path or branch filtering can skip.
