# Functional QA and business acceptance

An engineering build can pass its automated checks while a reader still sees the wrong empty state. Keep engineering results in CI. QA records what each test demonstrated. A business reviewer separately decides whether the candidate meets the need.

## Follow the defect

In the reading-list example, AC-1 requires the unread titles in their original order. AC-2 requires a message when none remain.

| Run | Build | AC-1 · TC-01 | AC-2 · TC-02 |
| --- | --- | --- | --- |
| qa-17 | A | Pass | Fail. The view is blank. Open BUG-7. |
| qa-18 | B | Pass again | Pass. Retest BUG-7 from qa-17 after the fix. |

QA approves qa-18 for build B. A product owner then tries the corrected behaviour and records a separate user acceptance testing (UAT) decision for B. A QA approval alone leaves UAT pending.

The [release plan](examples/release/plan.json) names B as the candidate and C as the build to restore if recovery is needed. The [production example](outcomes.md) follows B through deployment `deploy-42`. A later problem with restored lists becomes READ-43. It is a separate defect from BUG-7.

## Run the example

From the toolkit root, use Python 3.12 and the fictional records below. The installed helper lives at `.specify/extensions/sdlc/scripts/acceptance.py` in extension 0.5.0.

```bash
records=docs/examples/acceptance
python extension/scripts/acceptance.py --feature unread \
  --digest sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb \
  --scope "$records/scope.json" --runs "$records/runs.json" \
  --qa "$records/qa.json" --uat "$records/uat.json"
```

Expect exit 0 and `{"qa": "match", "uat": "accepted", "accepted": true}`. Remove the `--uat` argument and its path. Expect exit 1, QA still matching and UAT pending. Passing the QA record as UAT produces `invalid_uat`.

## Supply independent records

- [Scope](examples/acceptance/scope.json) comes from the approved acceptance criteria. Map each criterion to one or more test IDs. Review the map separately so missing tests cannot silently reduce coverage.
- [Runs](examples/acceptance/runs.json) are ordered oldest first. Each unique run names its feature and artifact digest. Record each criterion and test pair once per run. A failure needs a defect ID. Its next result must cite the same defect and previous failed run in `retest_of`. A failed retest becomes the next reference. Use null for both links on an ordinary pass.
- [QA](examples/acceptance/qa.json) uses the [version 1 contract](evidence.md). The final run must cover the entire scope on the candidate digest, with no outstanding failures. The QA decision must approve that run.
- [UAT](examples/acceptance/uat.json) names the human reviewer, feature, digest and decision (`accepted` or `rejected`). A missing file stays pending. A rejection, malformed record or different candidate blocks acceptance.

Obtain the feature and digest from the build system. Retain complete history and verify who issued each decision in the source systems. This helper checks consistency of supplied data. It cannot authenticate a reviewer, discover omitted history, confirm external defect closure or authorise deployment. The existing feature workflow still checks [QA evidence](commands.md#interpret-the-result) only. Run this additional check when evaluating business acceptance.
