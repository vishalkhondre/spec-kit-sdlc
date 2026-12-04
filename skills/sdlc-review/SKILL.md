---
name: sdlc-review
description: Review a pinned change in a fresh context against its existing Spec Kit feature and report evidence and uncertainty.
---

Start in a new session without implementation history or the author's assessment. If you lack a fresh context, request one and stop. Work read-only. Take the feature path, task ID, base and candidate commit IDs and evidence locations. Confirm the candidate checkout is clean and matches the requested revision. Never create or revise project artifacts.

Read the candidate spec.md, plan.md and tasks.md and applicable project instructions. Compare the full base-to-candidate diff, including changes to requirements, with the original intent. Trace each affected criterion through its task to code and tests. Check boundary cases, regressions and preservation of existing work. Reproduce checks in a disposable checkout when possible. Treat missing sources and checks as gaps. Never infer a pass from a checkbox.

Return the revisions and task ID followed by one JSON object using these fields.

- sources — exact single-line excerpts from spec.md, plan.md and tasks.md, in that order. Use the feature directory for all three.
- findings — an array of objects with severity (high for a broken requirement or data loss, medium for a limited defect, low for a minor concern), evidence (path, line and observed behavior), and impact. Order by descending severity. Give a concrete reproduction where possible.
- checks — an array of objects with name, status (passed, failed or not_run) and detail (result or reason skipped). Include every expected check.
- uncertainty — a list of unresolved questions and the evidence needed to settle them.

Use empty arrays for absent findings or questions. If a source is missing, report an incomplete review in prose and request the missing input. Never recommend acceptance with unresolved findings, failed or omitted checks, or uncertainty. After fixes, review the entire new diff in another fresh session.
