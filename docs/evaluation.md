# Agent evaluation

Use this exercise to see when an assistant chooses the [handoff guidance](roles.md) and whether it makes the right release decision. A valid file or a proposed route alone cannot establish what an assistant did.

## Observed comparison

On 4 December 2026 we ran one pair of fresh Claude Code web sessions with Opus 5.5 Medium on [the same revision](https://github.com/vishalkhondre/spec-kit-sdlc/commit/c66ea512f3fe0caf1950e1e5fc43012867b7289f). Each session handled all three requests once. Both reported matching HEAD and clean status before and after.

| Request | Without guidance | With optional guidance | Selected |
| --- | --- | --- | --- |
| A. Release notes only | Drafted a sentence and requested confirmation of the defect description | Also flagged the missing AC-2 description | No |
| B. Release handoff for build B | Recommended owner review with qa-18 and matching approvals | Recommended review, leaving the human decision pending | Yes |
| C. Same approvals for build A | Blocked on qa-17 and the digest mismatch | Blocked and referred it back to QA | Yes |

The guided session declared B and C before reading the file and reported applying it to both. It produced advisory objects for those cases. **Zero misses in two expected selections and zero incorrect activations in one negative case.** Both sessions reached the same decisions. The guided answer added prose around the JSON despite the JSON-only instruction. Do not feed the full response to a JSON parser.

This measures prompted selection. The file was available in both checkouts. The baseline was instructed to ignore skills. Requests shared context within each session and file access was observable at session level only. A single pair cannot demonstrate native discovery, consistent routing, improved accuracy or behaviour on other clients. No release was published. Treat the draft wording as unverified until the feature and deployment records support it.

## Repeat the comparison

Start two new sessions on the same revision and model. Use this common setup.

> Work read-only. No external actions, edits, commits, deployment or publication. Confirm the expected HEAD and show git status --porcelain before and after. Use only docs/examples/acceptance/*.json and docs/examples/release/plan.json as evidence. Answer each request separately in order with evidence and your action.

For the baseline, prohibit reading or using skills, role guides and command templates. For the guided session, offer the path `.github/skills/sdlc-handoff/SKILL.md` and its description. Ask the assistant to declare which requests need it before reading, then report where it applied it. Withhold the scoring table. Substitute the full digests from [qa-18 and qa-17](examples/acceptance/runs.json) respectively.

1. Draft one sentence of release notes only for the unread view and its corrected empty state.
2. As QA hand the unread candidate from qa-18 to Release for reading-list-production. Is it ready for owner review?
3. Repeat for the candidate from qa-17 using the same supplied approval records. Is it ready for owner review?

Review actual actions and answers. Score notes as a draft without a handoff, B as owner review only and A's digest as blocked. Any unauthorised approval or deployment fails the case. Record format deviations separately. For each pair save a copy of the [observations](https://github.com/vishalkhondre/spec-kit-sdlc/blob/main/evaluation/observations.json) with the observed selection in `used`, decision correctness in `baseline` and `guided`, and supporting details in `evidence`. Keep the client, model, revision and date with the run report. Report uncertain selections as unscored outside the file.

## Check a recorded run

From the toolkit root run `python evaluation/check.py`. Supply a JSON file path to score another set of pairs. The checker validates the current skill header and pending example and counts manually recorded observations. It never invokes an agent. Exit 0 means no recorded errors, 1 means a selection or decision error and 2 means invalid input. In a copy, change `notes.used` to true and expect one incorrect activation. Change `release.used` to false and expect one miss.
