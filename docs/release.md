# Review release readiness

Use `speckit.sdlc.release` to find missing evidence before the project owner decides whether to deploy. It checks the same feature and artifact across [functional QA and UAT](acceptance.md) and the [release plan](examples/release/plan.json). It also compares the intended target with the target in the plan.

## Try the reading-list example

Run this from the toolkit root with Python 3.12. The fictional candidate is build B, which passed the retest for BUG-7. Build C represents an earlier known-good artifact reserved for recovery.

```bash
records=docs/examples/acceptance
python extension/scripts/release.py --feature unread \
  --digest sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb \
  --target reading-list-production \
  --scope "$records/scope.json" --runs "$records/runs.json" \
  --qa "$records/qa.json" --uat "$records/uat.json" \
  --plan docs/examples/release/plan.json
```

Expect exit 0, `ready_for_owner_review` and an empty list of blockers. Change only the target to `reading-list-test`. Expect exit 1 and `target_missing_or_mismatched`. The approved plan covers only the original target.

In a consuming project, use `.specify/extensions/sdlc/scripts/release.py` from extension 0.5.0. Supply the candidate feature and SHA-256 digest from the build system and the intended target from the project owner. Use the original evidence files from the relevant systems. Keep the existing feature workflow's QA check separate.

## Resolve blockers

| Report | What to check |
| --- | --- |
| `missing_or_unreadable_*` or `missing_plan` | Obtain the named file and confirm it contains readable JSON. |
| `qa:*` or `uat:*` | Check coverage, retest links, the QA decision and the separate business decision against the candidate. |
| `plan_candidate_mismatch` or `target_missing_or_mismatched` | Confirm the exact artifact and environment with the owner. Obtain a matching plan. |
| `missing_release_owner` or `release_not_approved` | Have the named owner review and approve the plan in the source system. |
| `missing_rollback` or a rollback field error | Record a different known-good digest, the trigger, the recovery procedure and how to verify recovery. |

A missing argument, failed command or unreadable result also stops the review. The checker treats plan text as data. It cannot establish who approved a record, whether the target exists or whether a rollback will work. The owner verifies those facts, reviews engineering checks and controls deployment and recovery in the project's own systems. The command performs neither operation.
