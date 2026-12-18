# Contributing

## Open an issue first

Every change to the standard starts as an issue. Most files here are copied by hand
into other repositories, so a change that lands here stays unmirrored everywhere else
until someone remembers it. The issue is where that cross-repository impact gets written
down, before the change exists.

Say what has to happen outside this repository: shared artifacts are mirrored by hand,
while labels are the exception, read from the origin by URL. The cross-repository
checklist is below; [docs/enforcement.md](docs/enforcement.md) has the enforcement
method, and the label set and customization reference are under `.ailura/standards/`.

File issues with the forms in `.github/ISSUE_TEMPLATE/` (blank issues are disabled).
If none of the forms fits, that is a finding about the templates: open it as a `docs:` or
`improvement:` issue.

## Branches, commits and pull requests

Follow the [`pr-writing`](.agents/skills/pr-writing/SKILL.md) skill for branch names, titles and the pull request body. Locally:

```bash
git checkout -b "fix/template-label-gap" main
```

Squash-merge, and use the pull request title as the commit message.

## Before opening a pull request

Run the linters and checks listed in [AGENTS.md](AGENTS.md); they only look at one file
at a time, so passing them does not mean the change is verified. `make check` runs them
all, and `make help` lists the shortcuts.

If you edit a pull request template, say which ones in the pull request. If you edit an
issue or PR template, the contract, or the label file, run the drift check:

```sh
uv run python scripts/validate_contract.py
```

Confirm `CODEOWNERS` still resolves: GitHub skips unparseable lines and owners without
write access.

```sh
gh api repos/ailuracollective/standards/codeowners/errors --jq '.errors'   # expect []
```

## Local hooks

Optional git hooks run the same checks on staged files, with lefthook:

```sh
uv sync
uv run lefthook install
```

`lefthook.yml` maps each check to the files it owns; a formatter that rewrites a file
re-stages it. The `commit-msg` hook validates the message with Commitizen
(`uv run cz commit` writes one interactively).

## What a finished change looks like

Merging here is the midpoint. A change is finished when the adopting repositories you
know of have the same content: shared artifacts mirrored by hand, and labels applied by
their workflow. Check, do not assume:

```sh
gh api /repos/ailuracollective/REPO/labels?per_page=100
```

When a shared artifact is added, renamed or moved, update
`.ailura/standards/adoption.toml` in the same change: it is the record of what adopters
must copy. `uv run python scripts/adopt.py --check-source` verifies it against the tree.

An adopter reaches a change only through its `STANDARDS_REF`: `latest-release` picks up
a new release, a pinned tag or SHA stays until it is bumped, and a branch moves.

None of these steps can be verified from here, because this repository does not track
who adopted it (see [docs/background.md](docs/background.md)). Finishing a change means
asking.

## Review

`main` requires one approving review from a code owner. Open a pull request anyway: the
review is what makes this repository worth trusting. One account holds write access, so
`enforce_admins` stays off and the rule is advisory;
[docs/enforcement.md](docs/enforcement.md) shows how to verify protection.
