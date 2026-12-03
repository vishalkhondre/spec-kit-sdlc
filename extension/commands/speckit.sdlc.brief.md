---
description: "Capture the problem, outcome, scope, owner and success measure before specification."
---

# Create a delivery brief

Use the request below as input.

$ARGUMENTS

Agree on a short lowercase identifier, owner, reader's problem, intended outcome, scope and measurable success condition. Ask for missing information. Never invent an owner or a target.

From the project root, pass each value as a separate literal argument to the installed Python 3 script. Quote values for the current shell. Example with fictional data:

```bash
python .specify/extensions/sdlc/scripts/brief.py unread --owner "Reading team" --problem "Readers scan finished books" --outcome "Find unread titles" --scope "Local list only" --measure "A mixed list shows every unread title once and no finished titles"
```

Show the resulting path and brief ID. If the brief exists, read it and ask before proposing edits. Never overwrite the file or create a branch. Hand the brief to native Spec Kit specification when the user is ready.
