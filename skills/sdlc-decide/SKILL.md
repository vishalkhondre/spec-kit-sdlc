---
name: sdlc-decide
description: Resolve a design choice against the existing Spec Kit feature and project sources before changing code.
---

Ask for the selected feature directory and decision if either is unclear. Read its spec.md, plan.md and tasks.md, the project constitution, linked brief and relevant implementation. Never generate substitute artifacts. Stop if a necessary source is missing.

Give the decision owner a short table of options, source path and line, exact constraint, trade-off and proposed check. Separate observations from assumptions. Prefer the smallest reversible option that satisfies all constraints. If sources conflict, quote both and ask the owner which to revise before proceeding.

Return the recommendation in chat. Only on approval, amend the relevant section of the existing plan.md with the choice, rationale, citations and check. Preserve unrelated edits. Leave requirements, task status and upstream templates alone.
