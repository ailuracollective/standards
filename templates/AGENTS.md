# AGENTS.md — instructions for agents working in this repository

> **Template, not a valid instruction set.** Replace every `TODO`; an incomplete
> `AGENTS.md` must not be read as the whole truth. Delete this banner and every `TODO`
> together, or do not copy the file. Everything outside them is a contract that survives
> completion: § Organization standards and § Completion requirements are true of every
> adopting repository and are not yours to rewrite. The one exception is the last line
> of § Completion requirements, which asks for this repository's own definition of done.

TODO: one line saying what this repository is and who reads this file.

---

## Organization standards

**Mandatory; read before anything else.**

The conventions live in
[.ailura/agents/organization-conventions.md](.ailura/agents/organization-conventions.md), not here. Do
not paste or restate them: if a rule is not in that file, it is not an organisation rule.
If the file is missing, search the repository and record the path in § Additional
references; if it is nowhere, stop and say so. Standards apply unless this repository
documents an exception in § Repository-specific conventions with its reason.

---

## Defaults

Link these; do not restate them:

- [.ailura/agents/organization-conventions.md](.ailura/agents/organization-conventions.md) — mandatory.
- [.github/workflows/policy.yml](.github/workflows/policy.yml) — the gate; complete.
- [.github/workflows/ci.yml](.github/workflows/ci.yml) — skeleton; no checks yet.
- [.github/workflows/release.yml](.github/workflows/release.yml) — skeleton; placeholder.
- [.ailura/standards/contract.toml](.ailura/standards/contract.toml) — the canonical issue and PR contract.
- [.ailura/standards/guides/issues.md](.ailura/standards/guides/issues.md),
  [.github/ISSUE_TEMPLATE/](.github/ISSUE_TEMPLATE/),
  [.github/PULL_REQUEST_TEMPLATE/](.github/PULL_REQUEST_TEMPLATE/),
  [.ailura/standards/labels.yml](.ailura/standards/labels.yml),
  [.github/CODEOWNERS](.github/CODEOWNERS) — the standard artifacts.

No language or toolchain is fixed; the stack that fills `ci.yml` and `release.yml` is
this repository's choice.

## Repository scope

TODO: what this file covers, which directories are in scope, and any an agent must not
touch. Agents read the nearest `AGENTS.md` above the file; say so if a subdirectory has
one.

## Repository context

TODO: what the project is for, its stack (or that none is fixed), entry points, and what
each directory holds.

## Repository-specific conventions

TODO: house rules that differ from the organisation standards, recorded as `<rule>` — we
do `<what we do>` because `<reason>`. A rule that matches the standards does not belong
here.

## Development instructions

TODO: fresh clone to running project — install, generate, build, run, with exact commands.

## Testing and validation

TODO: the checks this repository actually runs, as copy-pasteable commands, and what a
failure looks like. They must be real commands.

## Git and pull requests

TODO: branch naming, commit convention, and what a pull request needs — title format,
required sections, label, reviewer.

## Documentation

TODO: where documentation lives, what changes with the code, and what "documented" means
here.

## Additional references

TODO: files to read before working, and why. If the conventions live elsewhere, record the
path here and correct the link in § Organization standards.

## Completion requirements

A repository's `AGENTS.md` is **valid** when every line below holds; this section is not
deleted when the file is completed.

- [ ] No `TODO` marker remains anywhere in the file.
- [ ] The organisation conventions reference resolves, or its found path is recorded.
- [ ] Every linked file exists at the path given.
- [ ] Every section is true of this repository, with nothing left from the template.
- [ ] Every departure from the standards appears in § Repository-specific conventions
      with a reason.
- [ ] The commands in § Development instructions and § Testing and validation run here as
      written.

Check them by hand:

```sh
grep -n 'TODO' AGENTS.md                                    # expect no output
git ls-files --full-name | grep -E '(^|/)organization-conventions\.md$'
grep -oE '\]\([^)]+\)' AGENTS.md | tr -d ']()' | while read -r p; do
  [ -e "${p%%#*}" ] || echo "MISSING: $p"
done
```

TODO: add this repository's own definition of done here, if it has one.
