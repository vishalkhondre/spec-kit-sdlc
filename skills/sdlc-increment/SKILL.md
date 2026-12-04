---
name: sdlc-increment
description: Implement one ready task from an existing Spec Kit feature and verify its acceptance criterion.
---

Read spec.md, plan.md and tasks.md in the selected feature directory. Use the approved decision and project instructions. Stop for missing artifacts, conflicting requirements, incomplete prerequisites or ambiguous scope. Never regenerate the feature.

1. Identify one unchecked task by ID, cite the criterion and plan section, and inspect existing changes. Preserve other work. State the expected behavior and how to undo this increment.
2. Reproduce the gap with a focused check. Record the actual baseline. Implement only this task, including affected examples and docs. Run the focused check again, a rejection case and relevant regressions.
3. Inspect the entire diff for scope and unintended changes. Report commands, results and skipped checks with reasons. Leave the task open on failure or missing required evidence. Otherwise mark only its existing checkbox in tasks.md.
4. Hand off feature path, task ID, base and candidate commit IDs and evidence locations. Stop before the next task. Request a fresh review without passing your reasoning or a proposed verdict.
