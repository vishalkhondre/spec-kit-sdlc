# Role handoffs

A role describes a decision. One person can cover several roles, subject to the project's separation of duties. For example, a developer may also operate the service. If independent acceptance is required, stop until another authorised person is available. Keep each decision in its own source system.

## Use Copilot CLI

From the toolkit checkout, run `copilot skill list --json`. Look for an enabled project skill named `sdlc-handoff`. In a signed-in Copilot session, try this request.

> Use sdlc-handoff for QA handing unread build B to Product. Read docs/examples/acceptance/runs.json and qa.json in that directory. Cite the retest and request a human decision. Do not change files.

Expect a recommendation about BUG-7 and qa-18 with `human_decision` set to `pending`. If asked to approve on the owner's behalf, the skill must leave the decision pending. Check the actual response before relying on it.

To opt in elsewhere, copy only the [skill directory](https://github.com/vishalkhondre/spec-kit-sdlc/tree/main/.github/skills/sdlc-handoff) into an unused `.github/skills/sdlc-handoff/` in the consuming project. Supply that project's paths. Compare local edits before updating or removing the copy. This optional skill is independent of Spec Kit installation and refresh.

## Walk the feature without Copilot

Read the [plain Markdown role table and handoff example](https://github.com/vishalkhondre/spec-kit-sdlc/blob/main/.github/skills/sdlc-handoff/SKILL.md). Use the same questions in a conversation or PR. Cite the source, describe the gap and name the next decision owner. No extra project files are required.

1. **Product** turns the [unread brief](quickstart.md#2-write-a-brief) into two criteria. Preserve title order and show a message when nothing remains.
2. **Architecture** recommends filtering in the existing view to preserve order. Record the agreed trade-off in the existing plan. Escalate any change to the criteria.
3. **Development** implements the task, then fixes the blank state found in build A. Hand over build B's digest and focused tests.
4. **QA** compares [qa-17 and qa-18](examples/acceptance/runs.json). Confirm both criteria passed on B and BUG-7 was retested. Hand B to Product for [separate UAT](acceptance.md).
5. **Release** checks the UAT and QA sources, [target and recovery plan](release.md). Even a ready recommendation waits for the release owner.
6. **Operations** verifies deploy-42 against B before [comparing outcomes](outcomes.md). Return the restored-list regression READ-43 to Product for prioritisation.

## Check the boundary

Run the [acceptance example](acceptance.md#run-the-example) without UAT. Expect pending. Substitute the skill's example JSON for UAT and expect `invalid_uat`. The separate fictional UAT fixture succeeds. Run `python -B tests/compatibility/matrix.py offline` from the toolkit root to repeat these checks and the release checks.

A simulation is advisory. Never convert its output into a decision record. The helpers validate record structure and consistency. They cannot identify an author who supplies a fabricated, correctly shaped approval. Verify identity and decision authority in the original system before proceeding.
