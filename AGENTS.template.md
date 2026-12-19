# AGENTS.md

> **Template.** Replace every `TODO`, run the adoption checks below, then delete this
> banner, the checks and the `TODO`s. An incomplete `AGENTS.md` must not be read as the
> whole truth. § Agent instructions and § Security and workflows are shared contracts;
> do not rewrite them.

Adoption checks (delete this block when done; the standards guidance keeps a copy):

- [ ] No placeholder marker remains anywhere in the file.
- [ ] Every linked file exists at the path given.
- [ ] Every section is true of this repository, with nothing left from the template.
- [ ] Every departure from the standards appears in § Repository conventions with a reason.
- [ ] Every command named in § Repository conventions runs here as written.
- [ ] This repository's own definition of done is recorded, if it has one.

```sh
grep -nE 'TO[D]O' AGENTS.md                                  # expect no output
grep -oE '\]\([^)]+\)' AGENTS.md | tr -d ']()' | while read -r p; do
  case "$p" in http*|\#*) continue ;; esac
  [ -e "${p%%#*}" ] || echo "MISSING: $p"
done
```

TODO: one line saying what this repository is and who reads this file.

---

## Agent instructions

- Every repository has an `AGENTS.md` at its root. Read the nearest one above the file
  you are editing; the deeper file wins for the paths it covers.
- When unsure how to write something, start with the
  [supplemental writing guidance index](https://github.com/ailuracollective/standards/blob/main/todo/README.md);
  it is optional advice, never contract. Essential rules live in this file and the
  repository's templates, not only on an external page.
- Open every pull request as a draft.
- Run the repository's checks before pushing, not only before opening a pull request.
- Keep scratch files, logs and generated briefs outside the repository.
- Record repository-specific rules, and every departure from the organization
  standards, in this file with a reason.

## Security and workflows

- Workflow permissions are minimal: each job declares only what it needs.
- A workflow that executes code from a pull-request head never receives secrets, and a
  policy check does not execute the code under review.
- Every workflow job sets `timeout-minutes`.
- Checkout sets `persist-credentials: false` unless credentials are required.

## Portable guidance and optional integrations

The rules outside this section are portable: they need no Ailura-specific tool, command
or service. The integrations below are optional to that guidance and never prerequisites:

- **Supplemental writing guidance** (`ailuracollective/standards/todo`, indexed by its
  `README.md`): advisory only; requires network access to GitHub; ignore it when
  unavailable.
- **Issue and PR skills** (`.agents/skills/`): require an agent supporting project-local
  skills and a GitHub repository; each `SKILL.md` states its optional integrations'
  prerequisites and behavior when absent.
- **Workflows** (`policy.yml`, `triage.yml` and `labels.yml`, plus the opt-in `ci.yml`,
  `prepare.yml`, `release.yml` and `standard-sync.yml`): require GitHub Actions; the policy
  gate expects configured labels and `AILURA_PR_COMPLIANCE_TOKEN` for comments, label sync
  reads the standard labels by URL, and standard sync needs `AILURA_SYNC_TOKEN` and opens
  a draft pull request (`STANDARDS_REF` defaults to `latest-release`; `STANDARDS_OPT_IN`
  is only needed to list installed optional artifacts). When absent, rules remain
  conventions, labels are managed by hand, and updates are copied with the adoption CLI.

## Defaults

Link these; do not restate them:

- [.github/workflows/policy.yml](.github/workflows/policy.yml) — the gate; complete.
- [.github/workflows/triage.yml](.github/workflows/triage.yml) — issue triage; complete.
- [.github/workflows/labels.yml](.github/workflows/labels.yml) — label sync; complete.
- [.github/workflows/ci.yml](.github/workflows/ci.yml) — skeleton; no checks yet.
- [.github/workflows/release.yml](.github/workflows/release.yml) — skeleton; placeholder.
- [.github/ISSUE_TEMPLATE/](.github/ISSUE_TEMPLATE/),
  [.github/PULL_REQUEST_TEMPLATE/](.github/PULL_REQUEST_TEMPLATE/) — the standard artifacts.

No language or toolchain is fixed; the stack that fills `ci.yml` and `release.yml` is
this repository's choice.

## Repository conventions

TODO: the repository-specific facts an agent needs, kept short:

- Scope: what this file covers, and any directory an agent must not touch.
- Stack: language, toolchain, entry points, and what each directory holds.
- High-risk areas: where a mistake is expensive (irreversible actions, public
  contracts, releases) and therefore gets the most care.
- Commands: exact install, build, run and test invocations. A command that does not run
  here does not belong in this file.
- Documentation: where it lives, and what "documented" means here.
- Pull requests: branch naming, commit convention, title format, sections, label,
  reviewer.
- References: files to read before working, and why.
