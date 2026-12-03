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

## Run one feature

After [creating the brief](quickstart.md#2-write-a-brief), start from a clean, committed sandbox with the Git extension, the SDLC extension and a configured Copilot CLI. Review the brief first. Spec Kit 1.4.6 dispatches Copilot with automatic tool approval (`--yolo`). Use an isolated project with no sensitive data. The workflow uses Bash-compatible shell syntax.

```bash
unset SDLC_DIGEST SDLC_QA
specify workflow run "$work/toolkit/workflow/workflow.yml" -i feature=unread --json
```

Keep the run ID. The workflow checks for a nonempty brief and asks native specify to link it. Native plan, tasks, implement and converge follow. Git feature creation belongs to Spec Kit. If a step fails, inspect the existing feature context and fix the cause before resuming. Avoid starting a second run for the feature.

With no build evidence, expect a failed verify step. Check the brief link and implementation, then obtain the immutable digest from your build and a separate [QA record](evidence.md) using the brief ID as the feature. For a fictional retry with build A, use the quickstart's qa.json and replace RUN_ID below.

```bash
export SDLC_DIGEST=sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
export SDLC_QA="$PWD/qa.json"
specify workflow resume RUN_ID --json
```

If the digest differs, retain the original record and point SDLC_QA at the correct decision for the candidate. Resume the same run on the same branch. A successful comparison does not authorise deployment.

The [compatibility fixture](https://github.com/vishalkhondre/spec-kit-sdlc/blob/main/tests/compatibility/workflow.py) exercises the workflow engine with simulated Copilot dispatch. Live agent behaviour remains unverified.
