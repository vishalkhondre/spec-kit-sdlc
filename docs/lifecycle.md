# Follow a feature through delivery

Select a stage to see who acts, what they need and what they pass on. The example uses a fictional reading list. The project owner controls deployment and recovery.

???+ example "1 · Brief — What should change?"
    The product owner writes down the problem. Readers spend time scanning books they have finished. The team agrees that the filter must preserve the original order and hide finished titles.

    **Output** — [A brief](quickstart.md#2-write-a-brief) with an owner and a measurable result.

??? example "2 · Specify — What will count as done?"
    The team uses native Spec Kit to create the feature and links the brief. Include a mixed list, an empty list and a list with no unread books. Clarify what the reader sees in each case.

    **Output** — A linked feature specification with acceptance scenarios.

??? example "3 · Plan and build — What remains unfinished?"
    Engineering prepares the plan and tasks. [Check required decisions](commands.md#check-feature-readiness) with their owners before implementation and convergence. Optional questions remain visible. The [compatibility fixture](compatibility.md) deliberately leaves the display control unfinished. A working filter alone does not complete this feature.

    **Output** — Reviewed code, tests and a candidate artifact with a digest.

??? example "4 · Verify — Was this candidate tested?"
    QA records the feature, tested digest, test run and decision. CI compares that record with the candidate. If B replaces A, keep the history for A and retest B. Link the [defect and retest](acceptance.md#follow-the-defect), then obtain a separate UAT decision from the business reviewer.

    **Output** — A [match or specific reason to stop](commands.md#interpret-the-result).

??? example "5 · Release — Who decides?"
    The release owner [reviews the candidate, approvals, target and rollback plan](release.md) before deciding whether to deploy. Record the deployed digest and run a smoke test. The verification command never deploys code.

??? example "6 · Learn — Did the change help?"
    The product owner [compares production results with the brief](outcomes.md) and records missing evidence explicitly. If readers still cannot find their next book, capture what went wrong and link a follow-up issue to the original brief.
