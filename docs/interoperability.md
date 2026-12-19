# Interoperability with ODD

[ODD](https://github.com/Gentleman-Programming/gentle-ai) (Organic Driven Development) is
Gentle-AI's development workflow. This standard can run inside an ODD-configured
repository, and ODD can run in a repository that has never adopted it. Neither is a
prerequisite for the other.

## Ownership

| Concern                                                     | ODD / Gentle-AI           | This standard                               |
| ----------------------------------------------------------- | ------------------------- | ------------------------------------------- |
| Workflow routing, task sizing, feature documents            | owns it                   | not involved                                |
| Issue and pull request text, labels, templates, policy gate | not involved              | owns it                                     |
| `AGENTS.md`                                                 | reads it                  | defines its shape                           |
| Skills                                                      | discovers and loads them  | ships them, opt-in                          |
| Memory (Engram)                                             | mirrors feature documents | optional; may index ADRs as a local pointer |
| Code review (RDD)                                           | owns it                   | owns PR metadata checks only                |

## Meeting points

- **`AGENTS.md`**: ODD reads the repository's file; this standard defines what it holds.
  Keep it short and true of the repository, as the template says.
- **Skills**: they are plain `SKILL.md`. The host agent decides which directories it
  scans; when a runtime reads another path (for example `.claude/skills/`), link or copy
  them there. The standard requires no specific host.
- **`todo/` guidance**: external and optional; ODD needs no access to it.
- **Pull requests**: RDD reviews a frozen code candidate and its result is informational;
  the policy gate checks title, labels, body and `status:ready`. They are complementary:
  do not duplicate one inside the other.
- **Feature documents**: `odd/tasks/` is working memory, not part of the published
  documentation structure. Link specs and ADRs from it instead of mixing the formats.
- **ADRs**: the repository file is the record. An Engram entry is a local, disposable
  index (path, status, one-line decision) that must be rebuildable from the repository,
  and it is never the authority for a status or a decision.

## Rules

- Never make this standard require Gentle-AI, ODD, Engram or a specific agent: the shared
  artifacts are plain text and must keep working by hand.
- Never put ODD-specific fields into the contract, templates or labels: an integration
  note belongs here, not in the shipped artifacts.
- Never make ODD depend on this standard either: an ODD repository without these
  artifacts still works.
- When both are installed and their rules conflict, the repository's own instructions
  decide; report the conflict instead of silently picking one.

## Verification

Each side must work alone: run the standard's checks with no Gentle-AI installed, and use
ODD in a repository with no Ailura artifacts. An integration that fails either test is a
dependency.
