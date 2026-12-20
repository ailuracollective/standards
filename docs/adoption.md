# Adoption

Copy rules and the adopter file set. Part of
[architecture.md](architecture.md).

## Divergences between copies

Copies drift in three layers, and the label check is where that shows;
[background.md](background.md) explains it. What differs between copies, before copying in
either direction:

- **Label file shape.** A bare sequence here; another repository may nest it under
  `labels:`. Both parse, so a mechanical copy changes the schema without failing. Port
  the target's header and reconciliation recipe.
- **Quote every color.** Unquoted hex resolves differently per tool and can reach the
  API as a number.
- **Field id casing and type.** Kebab-case here, snake_case elsewhere; only `textarea`
  here, other types are legitimate. The id is a URL fragment.
- **`blank_issues_enabled`.** `false` here; a per-repository choice.
- **Default pull request form.** Here it is inside the directory; others keep it beside
  it, or have none. The action defaults to the beside-the-directory path, so the inside
  layout must set `default-template`.

## The adoption manifest

[adoption.toml](../.ailura/standards/adoption.toml) is the record of every artifact an
adopting repository copies, and the only place that list is maintained. Each entry has a
mode:

| Mode         | Meaning                                                                 |
| ------------ | ----------------------------------------------------------------------- |
| `managed`    | the standard owns the file; a difference is overwritten                 |
| `reconciled` | copied once, then merged by hand; a difference is reported, not written |

`opt_in = true` artifacts (the skills, the `ci.yml`/`prepare.yml`/`release.yml`/
`standard-sync.yml` workflows, `orca.yaml`) are skipped unless
`--opt-in NAME` selects them; selecting `ci-workflow` also selects `prepare-workflow`.
Each skill is declared as its directory, so `references/`, `scripts/` and `assets/` are
copied with its `SKILL.md`.
`standard-sync.yml` itself is `managed`: its per-repository settings (`STANDARDS_REF`,
`STANDARDS_OPT_IN`) live in repository variables, so the sync can update the workflow
that runs it. Before the first sync replaces an existing copy, move its
`STANDARDS_OPT_IN` value into the repository variable of the same name: the managed file
no longer carries the list, and an unset variable selects the core set only.
`exclude` keeps a
per-repository file out of a directory artifact, such as `config.yml` and its
`blank_issues_enabled`.

```sh
uv run python -m cli.adoption.cli --list                 # what is shared
uv run python -m cli.adoption.cli ../my-repo --check     # drift, no writes
uv run python -m cli.adoption.cli ../my-repo --write     # apply
uv run python -m cli.adoption.cli ../my-repo --write --apply-reconciled
```

The script never deletes: a file in the target the manifest does not name is left alone.
Follow the target repository's own agent instructions and preserve its approved local
customizations. Never copy the internal contract, the validator or the overrides
reference into an adopting repository.
It copies from a local checkout, so the revision is whatever that checkout is at;
`--source` points it at another one and the report prints the source revision. `--check`
treats a missing file and a differing `managed` file as drift; a differing reconciled
file is reported because it is expected to differ (policy inputs, `AGENTS.md`, template
wording), and with only reconciled differences the exit code stays 0 and the sync
workflow opens no pull request: run the check by hand. `--diff` adds a unified diff,
standard against installed, for every differing file (truncated per file); it changes
neither the writes nor the exit code.

### Syncing an adopter

[templates/.github/workflows/standard-sync.yml](../templates/.github/workflows/standard-sync.yml)
is the optional pull-model sync, installed as `.github/workflows/standard-sync.yml` with
`--opt-in standard-sync-workflow`. On a schedule (or manual dispatch) it checks out this
repository at `STANDARDS_REF`, runs the adoption CLI with `--write` in the adopter, and opens a draft
pull request with the literal copy. `STANDARDS_REF` is a repository variable (or a
workflow env value) that defaults to `latest-release`: the newest published release,
resolved at run time. Set it to a release tag or full commit SHA to pin, or to a branch
name to track a moving ref on purpose; `latest-release` fails when no release exists.
The pull request body records the resolved ref and commit. Reconciled files that differ
are listed in the pull request body with their diff and never overwritten. It needs its own
`AILURA_SYNC_TOKEN` (contents and pull-requests write, plus the `workflow` scope or the
Workflows write permission to push workflow files; GitHub only skips it when that
workflow version already exists on another branch): a pull request opened with
`GITHUB_TOKEN` does not trigger CI. The policy gate is written for human pull requests
and this one has no linked issue, so the adopter must exempt the `standards/sync` head
ref or merge with its automation bypass.
