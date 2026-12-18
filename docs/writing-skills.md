# Opt-in writing skills

The [issue-writing skill](../.agents/skills/issue-writing/SKILL.md) and the
[PR-writing skill](../.agents/skills/pr-writing/SKILL.md) are language-neutral
procedures for agents. They add no contract rules, checks, permissions, or
dependency on a particular agent.

To use them, copy `.agents/skills/issue-writing/SKILL.md` and/or
`.agents/skills/pr-writing/SKILL.md` from a pinned revision into a repository
whose agent supports project-local Agent Skills. Reference them from the
destination's agent instructions if discovery is not automatic. Keep the
target's issue approval label, policy, and protected branches intact. Do not
replace the target's Rust or other language-specific skills.

Measure first-pass policy success and manual corrections per issue or pull
request. Track maintainer approval, access, infrastructure, and ordinary code or
test failures separately. A blocked issue must not be counted as a successful
implementation. Roll back a copy if a skill blurs ownership of approval or
encourages agents to report completion with incomplete applicable checks.
