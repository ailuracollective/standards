# Opt-in PR delivery skill

The [PR delivery skill](../.agents/skills/pr-delivery/SKILL.md) is a
language-neutral workflow for agents. It adds no contract rules, checks,
permissions, or dependency on a particular agent.

To pilot it, copy `.agents/skills/pr-delivery/SKILL.md` from a pinned revision
into a repository whose agent supports project-local Agent Skills. Reference
it from the destination's agent instructions if discovery is not automatic.
Keep the target's issue approval label, policy, and protected branches intact.
Do not replace the target's Rust or other language-specific skills.

Measure first-pass policy success and manual corrections per delivered PR.
Track maintainer approval, access, infrastructure, and ordinary code or test
failures separately. A blocked issue must not be counted as a successful
implementation. Roll back the copy if the skill blurs ownership of approval or
encourages agents to report completion with incomplete applicable checks.
Checks that only run out of draft must still pass before delivery is complete.
