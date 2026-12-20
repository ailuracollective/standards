# Releasing

How to cut a release, whatever the tool. The tool automates it; the rules are yours.
How this repository does it: [docs/releases.md](../docs/releases.md).

## Vocabulary

- **Version**: `vX.Y.Z`, always semver with the `v` prefix on the tag. Never `1.2`, `v1`
  or a date.
- **Release**: the record of that version. The tool updates version and changelog, and the
  process creates the tag and the notes/artifacts.
- **Publish**: delivering built artifacts to consumers (registry, package, deployment),
  with its own authorization and credentials. A release can exist unpublished.

## Branches

- `main` is the newest major: develop and release the current line there.
- Each older major keeps `vX` (for example `v1`, `v2`) for backports and patch releases.
- Fix on `main` first, then backport to every affected `vX`; never develop a feature on a
  `vX` branch.
- Cut a `vX.Y.Z` tag from the branch that owns the major.
- Never merge `vX` into `main` to update it: forward the fix, not the history.

## Rules

- One source for the version: the manifest. A tag that disagrees with it is a bug, and the
  selected tool updates it: never by hand.
- Derive the version and the notes from the reviewed history, not from memory.
- Release only from a reviewed revision on the branch that owns the major, never from a
  dirty tree.
- Tag once, and never move or reuse a tag: consumers may already have it.
- Keep every artifact traceable to the tag and commit it was built from.
- Write the notes for a user: what changed and what to do.
- Make the process resumable: a failed release resumes, it does not start over.
- Releasing and publishing are separate steps, and publishing never changes the version
  or the tag.

## With release-please

[release-please](https://github.com/googleapis/release-please) is the default when the
project uses Conventional Commits:

- It opens a release pull request with the version bump and the changelog; merging it
  creates the tag and the release. Publishing the artifacts is still separate.
- Do not edit `CHANGELOG.md` by hand: the next run rebuilds it.
- The version lives in the manifest; change it through the release pull request.
- Exempt the release pull request from the pull request checks (policy and validation)
  by head ref, never by actor, and only when the head repository is the same: a fork
  controls its branch names. The tool generates it from the reviewed history, so it is
  assumed correct, and the merged commit is checked again on the branch. Exempting the
  actor would exempt everything it opens.
- Keep running what acts after the merge: the tag/release workflow and the branch checks
  on the merged commit.

## Custom release

When the project has its own script or workflow:

- Read the version from the manifest, not from the latest tag by date.
- Generate the notes from the commits since the last tag, grouped by type.
- Tag the exact commit you built and tested, and record it in the release.
- Keep the release step (version + tag) and the publish step (registry, deploy) apart.
- Dry-run first, and make every step idempotent.

## Do not

- Put tokens in logs or command lines.
