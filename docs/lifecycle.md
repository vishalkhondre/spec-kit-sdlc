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

## What if every book has been read?

“Show unread books” sounds precise until the filter leaves a blank screen. Did the reader finish every book, or did the app lose the list? In spec-driven development, the team agrees on what the reader should see before choosing how to build it.

These excerpts illustrate files in your own project. The folder name depends on your feature. The [example workflow lists the native Spec Kit commands](https://github.com/vishalkhondre/spec-kit-sdlc/blob/main/workflow/workflow.yml) used here.

1. **Why bother?** The product owner writes a [brief](quickstart.md#2-write-a-brief) in `briefs/unread.md`. “Help readers find their next book without scanning finished titles. Show each unread title once and hide finished books.”
2. **What must the app do?** The team uses `speckit.specify` and [links the brief](commands.md#link-the-brief) from `specs/001-unread/spec.md`. The requirement says the reader must be able to tell when no unread books remain.
3. **What would count as a pass?** In the same specification, the product owner and tester agree on acceptance criterion **AC-2**. Given two finished books and no others, when the reader selects Unread, the view shows “No unread books” and no titles.
4. **How will it work?** With `speckit.plan`, the developer records a choice in `plan.md` beside the specification. Filter a copy of the list so switching back to All still shows both books.
5. **What work can someone pick up?** With `speckit.tasks`, the developer adds a task to `tasks.md` in the same folder. Show the message when the filtered list is empty and add a test for AC-2.

If the specification only says “show an empty result”, ask the product owner whether a blank screen is acceptable. Record the answer in `decisions/unread.json`, edit AC-2 in the existing `spec.md` and update the task and test. [Check readiness](commands.md#check-feature-readiness) again. The check can tell you a decision is recorded. Someone still needs to read AC-2 and compare it with the answer.

### Did the message help?

Start with the [failed run](examples/acceptance/runs.json). Test TC-02 failed on build A in qa-17. The [test scope](examples/acceptance/scope.json) takes you back to AC-2 and the specification links back to the brief. Follow AC-2 forward to [the retest](acceptance.md#follow-the-defect) and you can see that build B passed in qa-18. Before release, the team still has no evidence that readers understand the message.

The [first production observation](examples/outcomes/initial.json) reports correct titles across 12 sample lists. It says nothing about how readers interpreted an empty view. Here’s one follow-up the product owner could try. Ask five readers to filter an all-finished list. Ask “What happened to your books?” before offering hints. Count how many explain that the books are still there and all are finished. If anyone thinks the books disappeared, [record what confused them](outcomes.md) and try clearer wording.
