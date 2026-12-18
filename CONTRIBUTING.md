# Contributing

## Open an issue first

Every change to the standard starts as an issue. The files here are copied by hand
into other repositories, so a change that lands here stays unmirrored everywhere else
until someone remembers it. The issue is where that cross-repository impact gets
written down, before the change exists.

Say what has to happen outside this repository. A label change starts in
`.ailura/standards/labels.yml` and reaches adopters through their labels
workflow; their `.github/labels.yml` overrides and `policy.yml` inputs still have to be
reconciled by hand. For `type:*` labels, `type-labels` must also change; for
`complexity:*` labels, the contract, validator, docs, and readiness migration guidance
must change together. A renamed label keeps its old name in `aliases` for one sync, or
the old label is deleted and its issue associations are lost.

File issues with the forms in `.github/ISSUE_TEMPLATE/` (blank issues are disabled).
If none of the forms fits, that is a finding about the templates: open it as a
`docs:` or `improvement:` issue.

**A need that belongs to one repository is not a change to the standard.** An extra
label, a house colour or a dropped label goes in that repository's own
`.github/labels.yml`; a stricter title length or another gate input goes in
`overrides.toml`. Promoting it into the core is a separate decision, taken in an issue
once several repositories want the same thing. See docs/customization.md.

## Branches

`main` is the only branch, and it is protected. Name branches
`<type>/<description>`, lowercased, where `<type>` is the pull
request title type of the change: `build`, `chore`, `ci`, `docs`, `feat`, `fix`,
`perf`, `refactor`, `revert`, `style`, `test`. `breaking-change` is not a branch
type; use the type of the underlying change. This is a convention: no gate here
checks the branch name.

```bash
git checkout -b "fix/template-label-gap" main
```

## Commits and pull request titles

Use Conventional Commits. The type is not decoration: the title check reads it, and
the body check compares the body against the template named for it — `fix:` is
checked against `.github/PULL_REQUEST_TEMPLATE/fix.md`.

- `fix: name the label each issue template actually applies`
- `docs: state that a manifest is a record, not a mechanism`

To start from the right form, open the pull request with `?template=<type>.md` in the
URL. Squash-merge, and use the pull request title as the commit message.

## Before opening a pull request

`policy.yml` checks the linked issue, the type label, the title, and the body's
sections. Nothing else is checked for you. Run the linters. Linters only look at one
file at a time, so passing them does not mean the change is verified.

At minimum, confirm `CODEOWNERS` still works. GitHub skips any line it cannot parse,
and silently drops any owner without write access:

```sh
gh api repos/ailuracollective/standards/codeowners/errors --jq '.errors'   # expect []
gh api /repos/ailuracollective/standards/collaborators --jq '.[] | select(.permissions.push) | .login'
```

If you edit a pull request template, say which ones in the pull request, and confirm
the common headings are unchanged. The required four appear in every file and are
identical across them; the optional ones appear only where they apply. An unintended
difference makes the gate demand different bodies in different repositories.

If you edit an issue template or the canonical contract, run the drift check:

```sh
uv run python scripts/validate_contract.py
```

## What a finished change looks like

Merging here is the midpoint. A change is finished when:

1. Every adopting repository you know of has run its labels workflow against the same
   standard revision. Check, do not assume:
   `gh api /repos/ailuracollective/REPO/labels?per_page=100`
2. Every `policy.yml` agrees, if labels or types changed.
3. Every changed label has been applied to each remote by that workflow. Editing a
   local label file changes no remote.
4. Every adopting repository you know of has been audited for `status:ready` issues
   missing a complexity label or carrying conflicting `complexity:*` labels, and
   any issues found have been remediated or recorded.

None of these steps can be verified from here, because this repository does not
track who adopted it (see [docs/background.md](docs/background.md)). Finishing a change
means asking.

## Review

`main` requires one approving review from a code owner, and `.github/CODEOWNERS`
gives every path to `@SiddharthaGF` — the only account with write access. So
`enforce_admins` is off and that person can merge their own work. Open a pull request
anyway: the review is what makes this repository worth trusting.

Making the requirement binding takes one step outside the code: grant write access to
a second person, then turn `enforce_admins` on.
