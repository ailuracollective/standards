---
name: pr-delivery
description: Deliver a GitHub issue through a pull request. Use before accepting an issue for implementation, preparing a draft, or reporting that a pull request is ready for review.
---

# Deliver an issue through a pull request

## Gate the work before spending tokens

Read only enough of the destination's trusted policy and issue metadata to
identify the configured approval label and compare it with the current labels.
If the issue is closed, is still in review, lacks approval, has contradictory
statuses, or cannot be read, stop before opening references, inspecting code,
planning, implementing, or opening a branch or PR. Report the issue and the
missing or contradictory status. Do not apply a maintainer label on your own.
Recheck if the task resumes after a pause or before publishing.

## Materialize the task and prepare a draft

1. Read the destination instructions and the issue. For each normative
   reference, record the requirement it contributes. Treat background separately.
   Report an inaccessible required reference or material conflict as a blocker;
   don't guess at a missing requirement.
2. Follow the destination's current title, closing-reference, template, and
   label policy. Resolve these from the trusted base, not the PR head. If the
   repository provides a preflight command, use it and address all findings
   together. Do not change the issue's approval to make preflight pass.
3. Open or resume the exact head/base draft, explicitly link the issue, and
   apply the correct type label. Re-read the remote metadata before any
   transition out of draft. If writes fail, report the blocker and leave it
   in draft. Do not create a second PR to retry.

## Keep ownership until the current checks are resolved

When authorized, mark the draft ready after metadata is verified. Use GitHub's
current head SHA and the repository's required checks. Fix metadata failures in
the PR, and fix code or test failures in scope. After another push, observe
results on the new SHA. A success on a previous head, a missing or pending
check, an inaccessible required set, or a skip without an explicit policy
exception is not a pass. Report the PR, the exact checked revision and any
blocker. Do not merge without explicit authorization.
