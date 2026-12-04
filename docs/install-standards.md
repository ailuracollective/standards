# Installing the GitHub standards

This guide is for agents adopting the shared standards from
`ailuracollective/standards` into another repository. Read the target's own
`AGENTS.md` first; it is not replaced by this one.

## Preconditions

- Identify the target repository, its default branch, maintainers, and current
  `.github/` contents. Work on a branch and open a pull request.
- Get permission to change the repository and, separately, to create or update labels
  and configure secrets or branch protection.
- Read the source [contract](../.ailura/standards/contract.toml), the target's `AGENTS.md`, and its
  conventions. Inspect the target's labels, templates, workflows, `CODEOWNERS`, remote
  labels, and customization record before copying. Missing files differ from
  intentionally customized ones.
- Pick one source revision and use it for every file; record it in the adoption pull
  request. Never assemble a mixed-version standard.

## Apply the standard

If the `ailura` CLI is available, run `ailura standards init` in the target first: it
copies the canonical artifacts, patches the gate with the recorded answers, and writes the
adoption record. It then offers [agent-handoff.md](agent-handoff.md), the prompt for the
part a literal copy cannot do: show it in the console, copy it to the clipboard, or leave
it. `--clipboard` and `--no-handoff` answer that question without asking it, for a scripted
run. Hand the prompt to an agent; the rest of this guide is the same work, written for a
human.

A revision that ships no handoff prompt says so and stops there. A tag this repository
deleted and recreated still resolves to the old commit in a local store; refresh it with
`ailura standards versions --download <tag> --refresh` before adopting again.

Work in the target repository. Paths below are relative to the source unless stated.

### 1. Compare and copy the canonical artifacts

| Source path | Target path |
| --- | --- |
| `.ailura/standards/contract.toml` | `.ailura/standards/contract.toml` |
| `.ailura/standards/guides/issues.md` | `.ailura/standards/guides/issues.md` |
| `.github/ISSUE_TEMPLATE/` | `.github/ISSUE_TEMPLATE/` |
| `.github/PULL_REQUEST_TEMPLATE/` | `.github/PULL_REQUEST_TEMPLATE/` |
| `.ailura/standards/labels.yml` | `.ailura/standards/labels.yml` |
| `.github/workflows/policy.yml` | `.github/workflows/policy.yml` |

These files are declarative: copying them enforces nothing. The only enforcing
artifact is `policy.yml`, and only because it calls the `ailuracollective/actions`
workflows.

**Migrating from an older copy.** If the target already has
`.github/CONTRACT.yml`, `.github/ISSUE_STANDARD.md`, `.github/labels.yml`, or
`.agents/organization-conventions.md`, compare each old artifact with its new
destination, move approved customizations into the new path, update every
reference to the old paths in the target repository, and remove the old copies
in the same pull request. Record the reason for any old copy that is retained.

Copy the organization's [conventions](../.ailura/agents/organization-conventions.md) to
`.ailura/agents/organization-conventions.md` if the target lacks them, reconciling an existing
copy. The source's `.ailura/standards/overrides.example.toml` is an optional schema example,
not configuration; record deviations in the target's `.ailura/standards/overrides.toml`
([customization](customization.md)). Preserve approved deviations and ask a maintainer
about unresolved conflicts. Do not overwrite files or remove remote labels by default.

### 2. Complete repository-specific skeletons

`templates/AGENTS.md`, `templates/.github/workflows/ci.yml` and
`templates/.github/workflows/release.yml` are starting points, not ready-to-run files.

- Complete every `TODO` in the target's `AGENTS.md`; preserve its instructions and
  mandatory organization links. Do not replace a valid file wholesale.
- Adapt CI to the real stack; do not install the source-only contract validator.
- Rewrite `CODEOWNERS`: copy the pattern structure, never the owners. The source's
  catch-all would make an outsider the code owner of every file.
- Ask separately whether releases and deployment are needed; neither is required.
- Replace `## Verification` in every PR template with an evidence prompt that fits the
  target: what proof to attach, and only checks CI does not already report.

### 3. Choose release and deployment options

Ask the owner whether the project needs versioning, changelogs, tags, releases, or
package publishing, and separately whether it needs deployment (provider, environment,
approvals, rollback). Inspect the stack and confirm assumptions.

For versioning and GitHub releases, [Google Release Please](https://github.com/googleapis/release-please)
is a common option; it is optional and does not deploy. If selected, configure
`release.yml`, `release-please-config.json` and `.release-please-manifest.json` for the
target's package type and version; do not assume the source's `simple` type applies.
Decide which release labels the target uses (the source overrides Release Please's
defaults with `release:pending` and `release:tagged`; these are not universal) and
reconcile only those names. Scope any release-PR exemption to release branches, not to
every bot-authored PR. Configure the target's own credentials; do not copy the source's
tokens or assume its token names apply.

If no releases are requested, install no release workflow, secrets, or labels. If there
is no deployment, create no workflow, environment, or credential. Document deployment
build, approval, and rollback independently. See [releases](releases.md).

### 4. Reconcile labels and policy

The target's remote labels, manifest, policy inputs, and live issue labels must agree.

1. Read the complete remote inventory:

   ```sh
   gh api --paginate --slurp 'repos/{owner}/{repo}/labels?per_page=100' \
     --jq '[.[][] | .name] | sort | .[]'
   ```

2. Compare every remote label against `.ailura/standards/labels.yml`, including every canonical
   `complexity:*` label, not only those named by forms or workflows. Reconcile the
   manifest shape and its recipe before replacing it; preserve approved local
   customizations. Copying the manifest does not create labels.
3. With authorization, create or update missing or mismatched labels from the reviewed
   manifest, then verify against the remote API. Do not delete unrelated labels. If the
   target uses `complexity:*` names with different meanings, stop and reconcile that as
   an explicit customization decision.

   A target carrying `/` names renames them; it never recreates them:

   ```sh
   gh label edit "type/bug" --name "type:bug"
   ```

   Creating `type:bug` and deleting `type/bug` silently drops the label from every item
   that carried it. Record each rename with its rollback.

4. Audit existing issue assignments: at most one `complexity:*` per issue; exactly one
   for `status:ready`, with `complexity:unknown` valid when evidence is insufficient.
   Keep the label the evidence supports and record issues still needing classification.
5. Check `.github/workflows/policy.yml`: `type-labels` must name the actual `type:*`
   labels, `title-types` the PR title types, and `approved-label` / `auto-label-name`
   real status labels. Review `title-min` / `title-max` and `skip-actors`. Do not
   conflate the type and title vocabularies. The shared workflow ships no branch-name
   check; a target that adds one does so as a local extension.
6. Check where the default PR template lives. Inside the directory, set
   `default-template`; the action otherwise assumes `.github/PULL_REQUEST_TEMPLATE.md`.

A target may keep a manifest nested under `labels:`; preserve its structure and
reconcile the entries against templates, policy, and remote labels. Do not copy or
adapt the source-only validator.

For the status comment, the source uses `AILURA_PR_COMPLIANCE_TOKEN` and a fixed
`comment-author`. A target configures its own `pull-requests: write` token plus matching
`comment-token` and `comment-author` in the policy job, and verifies comments on a test
PR. Alternatively, disable the status comment, remove the unused credentials, document
the deviation, and verify the remaining checks. Never widen read-only checker
permissions to post comments.

### 5. Validate the adopted configuration and permissions

The validator is internal to the source repository; do not copy it or add it to the
target's CI. Compare the copies against the pinned revision and verify templates, policy
inputs, and remote labels by hand. Adopters do not need Python or `uv`.

Configure real stack-specific lint, build, and test commands. Confirm each `CODEOWNERS`
account with the target's maintainers and check it has write access; the source's owner
is not a reviewer there. Preserve the catch-all, record approved owner deviations, and
verify branch protection and required checks in the target's settings.

Inspect policy and release/deployment workflows before supplying secrets. Never copy
token values between repositories or print them in logs.

## Verify the adoption

Before merging a change to this guide, run the adoption in a separate authorized test
repository and record the steps, commands, outcomes, and deviations. Compare every label
name against that repository's remote inventory. The test is not complete without
verifiable evidence in the pull request.

In the target, check and record:

1. Relative links in the completed `AGENTS.md` resolve; no `TODO` remains.
2. Copies match the pinned revision or have approved deviations.
3. Every label used by forms, policy inputs, and the complexity contract exists on the
   remote with the expected name; no core-family label keeps `/`.
4. `status:ready` issues have exactly one `complexity:*` label, or the unresolved cases
   are recorded as not verified.
5. The policy points at the actual default PR template and has consistent
   `type-labels`, `title-types`, and status labels.
6. CI uses real commands; optional release and deployment workflows exist only if
   requested, with checked labels, credentials, approvals, and rollback. Required
   checks, reviewers, and permissions reflect the target.
7. The adoption pull request lists the source revision, files copied, deviations,
   commands run, output, and any approvals or follow-up work.

If a check cannot be completed for lack of permission, credentials, or context, report
it as **not verified**. A passing linter is not installation success.

## Conflicts and recovery

Stop before any destructive change. For each conflict, record the source version, the
current content, the proposed resolution, and owner approval. Do not force-push or delete
files to make adoption look clean.

Keep changes on a branch so maintainers can review and revert them. Remote label, secret,
and setting changes need their own recorded rollback: reverting a commit does not undo
them. This is manual and one repository at a time; the origin does not propagate updates
nor track all adopters.
