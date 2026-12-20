# Releases

How release-please cuts releases here, and why the release pull request is exempt from
the policy gate.

## The flow

`release-please` runs on every push to `main`. When something is releasable it opens a
**pull request** with the version bump and changelog; merging it creates the tag and the
release. Nothing publishes directly, so a release is reviewed like any other change.
`release.yml` sets `cancel-in-progress: false`: a new push waits for a release in
flight.

Adopters consume a release through `STANDARDS_REF` in the optional sync workflow:
`latest-release` (the default) resolves the newest published release at run time, while
a tag or full commit SHA pins one revision until the adopter bumps it.

## Configuration

`release-please-config.json`:

- **`release-type: simple`** — no package; the version lives in
  `.release-please-manifest.json`.
- **`initial-version: 0.1.0`** — otherwise the first release is `1.0.0`, a compatibility
  claim nobody made.
- **`packages: { ".": … }`** — required: `parseConfig` builds `repositoryConfig` from it
  and `manifest.ts` dereferences it. Omitting it crashes on the first push.
- **`label: release:pending`** and **`release-label: release:tagged`** — override
  release-please's defaults and would be dropped silently if a remote copies the
  workflow without reconciling them. A remote still using `/` must rename both in the
  same change, or the open release pull request keeps a stale marker nothing relabels.

## The release pull request is exempt by head ref

Its head ref is `release-please--branches--<branch>` — hardcoded in release-please's
[`src/util/branch-name.ts`](https://github.com/googleapis/release-please/blob/main/src/util/branch-name.ts),
not configurable — with no type segment, no linked issue, no
template body and no `type:*` label. It cannot satisfy the policy checks, so
`policy.yml` skips the pull request policy job with:

```yaml
!startsWith(github.event.pull_request.head.ref, 'release-please--branches--')
```

Not `skip-actors`: the release account owns both tokens and posts every status comment,
so exempting the actor would exempt everything it opens. A head ref says what a pull
request *is*, and the condition also checks `head.repo.full_name == github.repository`:
a fork controls its branch names, so the ref alone proves nothing about origin. The
cost: an exempt pull request has no policy check and no status
comment. Making release-please satisfy the checks was rejected — the same issue named in
every release, with headings that exist only to be grepped.

`CI` skips it too, for the same head ref. The tool generates it from the reviewed
history, so it is assumed correct: it only bumps the version and the changelog, and the
merged commit is checked again on `main`. The condition sits on the `prepare` job, so
every job that needs it is skipped with it.

## The automation tokens

Each workflow function has its own secret; no value lives in the repository.

| Secret                       | Where                         | Function                                   |
| ---------------------------- | ----------------------------- | ------------------------------------------ |
| `AILURA_PR_COMPLIANCE_TOKEN` | `policy.yml`, `comment-token` | posts and edits the PR status comment      |
| `AILURA_RELEASE_TOKEN`       | `release.yml`, `token`        | opens the release PR; tags and releases it |

**`AILURA_PR_COMPLIANCE_TOKEN`** posts and edits the sticky status comment from the
`pull-request-policy` job. It must be a PAT of **AiluraKitty**, because the action
verifies `comment-author: AiluraKitty` with `gh api user` before writing. The token has
`pull-requests: write`; the job stays on `pull-requests: read`. If revoked or leaked,
comments stop and releases continue.

**`AILURA_RELEASE_TOKEN`** is release-please's `token` in `release.yml`: it opens the
release pull request and, on merge, creates the tag and release. It is the author
setting — GitHub attributes API commits to the calling token — so `GITHUB_TOKEN` would
make every release commit the bot's. Scope: `contents`, `issues` and `pull-requests`
write, plus write access to create tags. If revoked or leaked, the pull request opens
but fails at merge.

**`GITHUB_TOKEN`** is not used for comments or releases: a bot comment cannot be edited,
and release commits would be attributed to the bot. It is used for reads and by
`triage` to apply `status:needs-review`.

One token per function keeps each blast radius separate: the compliance token cannot
create tags, and the release token posts no comments.

## Rules

- Do not widen job `permissions` to `pull-requests: write` for the comment; the checking
  scripts only read.
- Do not go back to `GITHUB_TOKEN`, or merge the secrets: the split limits the damage.
- If the compliance token changes account, `comment-author` must change with it.
- The names must exist in repository secrets; a missing one fails the job.
