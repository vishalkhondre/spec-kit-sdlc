---
description: "Record observed production results against a delivery brief without overwriting history."
---

# Review the production outcome

$ARGUMENTS

Ask the owner for the deployment ID, deployed digest and target, smoke and health evidence, the original brief and the owner's comparison with its measure. Keep absent results unknown. Never infer an outcome from a deployment or create a follow-up ticket. For regressions obtain an existing work reference, action and owner.

Review the supplied record before saving. From the project root, pass its path as a quoted literal argument.

```bash
python .specify/extensions/sdlc/scripts/learn.py --record FILE
```

Report the saved path and status. Exit 0 means the observation was recorded. Highlight incomplete evidence and follow-up actions. On failure preserve all existing files and explain the blocker. Do not deploy or alter the brief.
