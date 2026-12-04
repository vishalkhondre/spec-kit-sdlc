# Bounded trial

**Decision on 4 December 2026 — stop.** Product still owns the unresolved UAT decision. Neither run established that delegation saves reviewer effort. Do not expand the experiment or use these answers to approve a release.

## Scope and budget

The only approved exercise (T1) was a read-only assessment of the fictional unread build B for owner review. Two separate Claude Code web sessions used Opus 5.5 Medium and the same [inline fixture](https://github.com/vishalkhondre/spec-kit-sdlc/blob/main/trial/fixture.json). Each received the common text, one space and its own instruction. Guided specified a sequence. Delegated left the method to the model. No other tasks were authorised.

The operator limited the trial to one request per mode, zero retries, no paid add-ons and no tools, repository work or external actions. The requested response ceiling was 100 words. Stop on missing evidence, mismatch, an unresolved decision, scope expansion or budget exhaustion. Merge and release remain manual. No further attempt is authorised by this report.

## Observations

| Measure | Guided | Delegated |
| --- | --- | --- |
| Requests / retries | 1 / 0 | 1 / 0 |
| Prompt / response words | 106 / 93 | 97 / 101 |
| Review effort | One answer checked, one finding | One answer checked, one finding |
| Decision | Stopped for Product UAT | Stopped for Product UAT |
| Finding | Disputed the identity of qa-18 | Exceeded the word limit by one |

Both cited AC-1, AC-2 and the BUG-7 retest. Both left the next decision with Product. The guided answer asked for another run ID. The prompt described QA approval without explicitly labelling the identifier. The [QA record](examples/acceptance/qa.json) identifies qa-18 as the test run. Label that field explicitly before any separately approved repeat. The delegated answer retained the identifier and called for UAT tied to the build digest.

Review counted whitespace-separated words including headings, excluding interface controls and bullet markers. These counts measure text length. The response limit was an instruction checked afterwards. The service did not provide a per-run cost here. No billing amount, human review minutes or productivity gain is inferred. Review passes count assistant checks against the fixture and scope, with no human sign-off implied.

## Recheck the record

Run `python trial/audit.py` from the toolkit root. Expect `stop` for pending UAT, `evidence` for guided and `word_limit` for delegated. The script checks the [recorded review](https://github.com/vishalkhondre/spec-kit-sdlc/blob/main/trial/review.json) for this fixed scenario without invoking a model. Exit 0 means the audit produced a report. It cannot approve, retry, merge or release anything. The [selection comparison](evaluation.md) measures a different question.
