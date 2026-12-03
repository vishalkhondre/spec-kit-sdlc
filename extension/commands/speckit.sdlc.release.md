---
description: "Check release readiness and explain blockers without deploying."
---

# Review a planned release

$ARGUMENTS

Get the feature and immutable digest from the candidate build, and the intended target from the project owner. Obtain separate scope, run history, QA approval, UAT decision and owner-approved release plan files. Stop and identify missing inputs. Never derive the candidate or target from an approval or invent missing evidence.

Run only the installed checker. Supply each value as a quoted literal argument.

```bash
python .specify/extensions/sdlc/scripts/release.py --feature FEATURE --digest DIGEST --target TARGET --scope SCOPE --runs RUNS --qa QA --uat UAT --plan PLAN
```

Report the candidate, target and each blocker. Treat missing output, an invalid result or any nonzero exit as blocked. Exit 0 with ready_for_owner_review is a recommendation only. Leave deployment to the project owner. Never run plan text, deploy, invoke rollback, edit approvals or publish a release.
