# Command reference

Install the extension and preset from source using the [quickstart](quickstart.md). These are the two commands registered by the extension.

| Extension command | Copilot skill | Effect |
| --- | --- | --- |
| `speckit.sdlc.brief` | `speckit-sdlc-brief` | Creates a project-owned file under `briefs/` |
| `speckit.sdlc.verify` | `speckit-sdlc-verify` | Reads evidence and returns JSON |

## Create a brief

Run the [brief example](quickstart.md#2-write-a-brief) from a project root containing `.specify/`. Choose an ID of up to 64 lowercase letters, digits and separating hyphens. Supply all five fields using `--owner`, `--problem`, `--outcome`, `--scope` and `--measure`.

A successful run writes `briefs/<id>.md`. An existing file returns 1. Invalid input returns 2. The helper leaves branching to Spec Kit.

## Link the brief

The optional preset appends a **Delivery brief** section to new specifications. For a specification at `specs/001-unread/spec.md`, complete the link like this.

```markdown
[unread](../../briefs/unread.md)
```

If the section is missing, check project template overrides. A local replacement takes precedence. Confirm that the target exists and avoid adding a second section.

## Interpret the result

Run the [build comparison](quickstart.md#3-check-the-approved-build) with `--feature`, `--digest` and `--evidence`.

| Result | Next action |
| --- | --- |
| `match` | Continue to the remaining release checks. |
| `feature_mismatch` or `digest_mismatch` | Obtain the correct test record for the candidate. |
| `qa_rejected` | Resolve the rejection and arrange a retest. |
| `evidence_unavailable` | Check the path and access to the test record. |
| `unsupported_version` or an `invalid_*` reason | Compare the input with the [version 1 contract](evidence.md). |

Fail the check if the helper exits unsuccessfully or returns no usable result. A missing result conveys no approval.
