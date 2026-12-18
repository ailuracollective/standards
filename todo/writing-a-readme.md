# Writing a README

The README is the human entry point, not the manual. It answers two questions in under
two minutes: what is this, and how do I start. Everything conditional belongs in `docs/`.

## Skeleton

```md
# Project name

One line: what it is and who it serves.
Status: active | experimental | archived

## Quick start

## Where to look

## What this repository does not do

## License
```

## Rules

- Budget: about 40 lines. If it grows, move the overflow to `docs/`.
- One owner per fact: do not repeat what `docs/` already says; link it.
- Quick start holds exact commands that work on a clean checkout.
- Where to look is a short list: each docs file with one line on when to open it.
- What it does not do prevents wrong expectations (no registry, no sync, no server).
- License is one line and a link.

## Do not

- Put architecture, invariants, or agent instructions here; `AGENTS.md` and `docs/` own those.
- Collect decorative badges.
- List commands CI already runs.
- Describe a future that is not in the repository.

## Checklist

- [ ] A reader knows what the project is after the first two lines.
- [ ] Every command in Quick start runs as written.
- [ ] Every linked path exists.
- [ ] Nothing here duplicates a docs file.
