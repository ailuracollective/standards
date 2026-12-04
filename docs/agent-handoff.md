# Finish the Ailura standards adoption

You are an agent working inside a repository where the declarative Ailura standard has
been copied manually. Automatic adoption, CLI generation, and handoff automation are not
implemented yet; this document is the contract a future CLI handoff must satisfy.

Complete the adoption. Work on a branch; open one pull request that a maintainer reviews.

## Ground rules

- **One pinned revision.** Every file you copy, read, or quote comes from the pinned
  standards revision recorded in the adoption pull request. Never assemble a mixed-version
  standard.
- **What the copied files define is the standard, not a draft.** Do not restyle, reformat,
  or rewrite those files unless reconciling an approved customization.
- **Never overwrite a differing file to make the adoption look clean.** Reconcile it, and
  record the deviation.
- **Never delete a remote label.** Rename it instead: a delete silently drops the label
  from every issue and pull request that carried it.
- **Never copy a secret value between repositories** and never print one.
- **Do not copy the standard repository's internal validators or tests**, and do not
  introduce Python or `uv` here. They are internal and not part of an adoption.
- **Ask only what belongs to the maintainers:** release, deployment, owners, permissions,
  and destructive remote changes. Batch the questions; do not ask one at a time.
- **Report anything you could not verify as `not verified`.** A green lint run is not
  installation success.

## 1. Read the adoption evidence

Identify the pinned revision from the adoption pull request or the maintainer who prepared
the copy. Confirm the current branch, `git status`, and `git diff` so you know what has
already been copied or locally changed.

If `.ailura/standards/manifest.toml` exists, read it as desired adoption configuration.
Use [adoption-manifest.md](adoption-manifest.md) as the schema reference. Do not treat the
manifest as proof that adoption ran, and do not treat an example
`.ailura/standards/manifest.lock` as an installed state. A real lock is future CLI output
generated only after a completed adoption.

Tell the user in one short paragraph what is already present, what the pinned revision is,
and what remains.

## 2. Already copied declarative artifacts

| Path | Expected state |
| --- | --- |
| `.ailura/standards/contract.toml` | copied verbatim or reconciled |
| `.ailura/standards/guides/issues.md` | copied verbatim or reconciled |
| `.github/ISSUE_TEMPLATE/` | copied verbatim, recursively |
| `.github/PULL_REQUEST_TEMPLATE/` | copied verbatim, recursively |
| `.ailura/standards/labels.yml` | copied and reconciled as a manifest only |
| `.github/workflows/policy.yml` | copied and inputs reconciled |
| `.ailura/agents/organization-conventions.md` | copied when absent or reconciled |

Manual adoption never installs `.github/CODEOWNERS` from the source's owners, never
installs the internal validators, never generates an actual `manifest.lock`, and never
touches remote labels, secrets, or settings. Those are yours.

Read the templates from the pinned revision instead of inventing a file:

```sh
git show <pinned-revision>:templates/AGENTS.md
git show <pinned-revision>:templates/.github/workflows/ci.yml
git show <pinned-revision>:templates/.github/workflows/release.yml
git show <pinned-revision>:.ailura/standards/overrides.example.toml
```

## 3. Complete the adoption

### 3.1 `AGENTS.md`

Write it from the template, then complete it for this repository.

- Every `TODO` is replaced with a real instruction, a real command, or a real path.
- Keep the template's structure and its organization links.
- Do not replace a valid existing `AGENTS.md` wholesale; fold the missing sections in.
- Verify every relative link resolves.

### 3.2 `CODEOWNERS`

- `keep`: leave the file as it is, but confirm each owner exists, is confirmed by the
  maintainers, and has write access.
- `skip`: if review routing is wanted, write a file that uses this repository's teams and
  copies only the standard's *pattern structure* — never its owners.
- `owners`: confirm the generated owners are real and have write access.
- Keep a catch-all entry. The source repository's owner is not a reviewer here.

### 3.3 CI

Take `templates/.github/workflows/ci.yml` and replace its skeleton with this repository's
real lint, build, and test commands. Keep `timeout-minutes` on every job. Do not add the
standard's contract validator.

### 3.4 Release

Read the manifest's release capability if present; otherwise ask the maintainer.

- Disabled: install no release workflow, no release labels, no Release Please files, and no
  release secrets. Nothing further here.
- Grouped or independent Release Please: install `.github/workflows/release.yml` and
  configure `release-please-config.json` and `.release-please-manifest.json` for this
  repository's real package type and version. Do not assume the standard repository's
  `simple` type applies. Decide and reconcile which release labels this repository uses;
  do not import another repository's release labels blindly. Scope the release-PR exemption
  to release branches, never to every bot-authored pull request. The target configures its
  own credentials; record the token name separately from the policy comment token.

If the maintainer has not chosen a release approach, ask once before installing anything.

### 3.5 Deployment

Read the manifest's deploy capability if present; otherwise ask the maintainer. A deploy
decision is not a workflow. If deploy is enabled, there is no template: ask for the
provider, environment, approvals, and rollback, then build the workflow. If it is disabled,
create no workflow, environment, or credential.

### 3.6 Labels on the remote

The manifest is declarative; nothing on the remote changed.

1. Read the complete remote inventory:

   ```sh
   gh api --paginate --slurp 'repos/{owner}/{repo}/labels?per_page=100' \
     --jq '[.[][] | .name] | sort | .[]'
   ```

2. Compare it with `.ailura/standards/labels.yml`, including every `complexity:*` label, not only
   the ones a form or workflow names.
3. With authorization, create what is missing and fix what mismatches. Rename labels that
   carry `/` to the colon form; never recreate and delete them. Record each rename with its
   rollback.
4. Do not delete unrelated labels.
5. Audit `status:ready` issues: exactly one `complexity:*` each, with
   `complexity:unknown` valid when the evidence is insufficient. Record what still needs
   classification.

### 3.7 Policy inputs and the PR template location

Read `.github/workflows/policy.yml` and check it against reality:

- `type-labels` names labels that exist on the remote.
- `title-types` matches the PR title types actually in use, and stays separate from
  `type-labels`.
- `approved-label` and `auto-label-name` name real status labels.
- `default-template` is set when the default form lives inside
  `.github/PULL_REQUEST_TEMPLATE/`.
- If `policy.status_comment` is on, the secret named by `comment_token` exists in the
  repository, `comment_author` is the account that posts it, and a test pull request shows
  the comment. If it cannot be enabled, disable it, remove the unused credential, and
  record the deviation.
- Never widen a read-only checker's permissions just to post a comment.

### 3.8 Customization record

If this repository deviates from the standard — a different label color or description, a
changed gate input, a dropped label, a reorganized manifest — declare it in
`.ailura/standards/overrides.toml`, using `.ailura/standards/overrides.example.toml` as the schema.
Every override, drop, and structural entry needs a `reason`; a level 3 entry also needs the
approving issue. The file declares; it configures nothing. To change behaviour, edit
`policy.yml`.

If nothing deviates, create no file.

### 3.9 Permissions, secrets, and branch protection

- Confirm every `CODEOWNERS` account has write access.
- Inspect every workflow before supplying a secret. Never reuse a token value from another
  repository.
- Verify branch protection and the required checks against what CI actually emits, using
  the GitHub API rather than assuming a configured rule is enforced.

## 4. Verify

Record evidence for each item. If a check cannot run for lack of permission, credentials,
or context, mark it `not verified`.

1. No `TODO` remains in `AGENTS.md`, and its relative links resolve.
2. Every installed file matches the pinned revision, or its deviation is recorded.
3. Every label used by forms, policy inputs, and the complexity contract exists on the
   remote with the expected name; no core-family label keeps `/`.
4. `status:ready` issues carry exactly one `complexity:*`, or the exceptions are listed.
5. The gate names the actual default PR template, and its type, title, and status labels
   all exist.
6. CI runs real commands; release and deployment workflows exist only if requested, with
   their labels, credentials, approvals, and rollback checked.
7. The pull request lists the pinned revision, the files copied, the deviations, the
   commands run with their output, and any approvals or follow-up work.

## 5. Report

End with a short report:

- the pinned revision and the repository it came from;
- what was already copied, unchanged;
- what you completed, per section above;
- every remote change, with its rollback;
- every deviation, with its reason;
- every `not verified` item and what is needed to verify it.

Do not claim the adoption is complete while a required item is unverified.
