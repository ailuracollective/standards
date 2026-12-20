# Guidance

Recommended ways to write the documents this standard defines. This folder is
non-normative: consult it when you do not know how something should be written, but never
let it override `contract.toml`, a template, or a repository's own instructions.

These files are not copied into adopting repositories. They live in the origin so every
project can read them from one place:
<https://github.com/ailuracollective/standards/tree/main/todo>.

## Consult when

| File                                                 | Consult when                                                                          |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------- |
| [writing-a-readme.md](writing-a-readme.md)           | a project needs a README and you are unsure what it holds                             |
| [writing-agents-md.md](writing-agents-md.md)         | you are writing or trimming a repository's `AGENTS.md`                                |
| [optimizing-context.md](optimizing-context.md)       | an agent reads too much, or you do not know where a fact belongs                      |
| [working-with-packages.md](working-with-packages.md) | a monorepo needs to say which package a change touches                                |
| [releasing.md](releasing.md)                         | a project needs to cut a release and you are unsure what the tool must not decide     |
| [publishing.md](publishing.md)                       | a release exists and you need to deliver its artifacts                                |
| [protecting-branches.md](protecting-branches.md)     | a repository needs rulesets that block direct pushes and force pushes on its branches |

## Rules for this folder

- Advice, not contract. If a template and a file here disagree, the template wins.
- One topic per file; short enough to read in one sitting.
- Link to the standard; do not restate it.
- Keep it current: guidance that no longer matches the templates is worse than none.
