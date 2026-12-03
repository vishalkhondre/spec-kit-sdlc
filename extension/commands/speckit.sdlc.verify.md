---
description: "Check whether the QA evidence applies to this exact feature and build."
---

# Verify a release candidate

$ARGUMENTS

Obtain the feature ID and immutable SHA-256 digest from the candidate build record. Obtain a separate JSON file from the QA system. Never fill missing candidate values from the QA evidence. If either source is unavailable, report that verification is blocked.

Run the installed helper from the project root, with each placeholder replaced by its quoted literal value.

```bash
python .specify/extensions/sdlc/scripts/verify.py --feature FEATURE --digest SHA256_DIGEST --evidence FILE
```

Report the exit status and JSON result. Only exit 0 indicates a match. A nonzero exit, missing result or unreadable response stops this step. Ask for corrected evidence for the same candidate before retrying. Never edit an approval to make it match. A match alone cannot establish who approved the build or authorise deployment.
