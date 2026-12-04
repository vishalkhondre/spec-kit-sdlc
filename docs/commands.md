# Command reference

Install the extension and preset from source using the [quickstart](quickstart.md). The extension registers the following commands.

| Extension command | Copilot skill | Effect |
| --- | --- | --- |
| `speckit.sdlc.brief` | `speckit-sdlc-brief` | Creates a project-owned file under `briefs/` |
| `speckit.sdlc.verify` | `speckit-sdlc-verify` | Reads evidence and returns JSON |
| `speckit.sdlc.release` | `speckit-sdlc-release` | [Checks release evidence and rollback readiness](release.md) without deploying |
| `speckit.sdlc.learn` | `speckit-sdlc-learn` | [Saves production evidence](outcomes.md) beside the original brief |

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

For criterion coverage, linked retests and a separate business decision, run the [functional acceptance helper](acceptance.md#run-the-example).

## Check feature readiness

After native tasks and before implementation, review the acceptance criteria with the people responsible for them. Record each open choice under a stable ID in `decisions/<brief-id>.json`. Keep this file with the project. For example, if AC-2 requires an empty result but leaves its display unspecified, save this as `decisions/unread.json`.

```json
{
  "version": 1,
  "feature": "unread",
  "questions": {
    "empty": {
      "criterion": "AC-2",
      "question": "What should readers see when all books are finished?",
      "owner": "Product owner",
      "alternatives": ["Show a message", "Show an empty list"],
      "required": true
    },
    "tone": {
      "criterion": "AC-2",
      "question": "Which tone should the message use?",
      "owner": "Content designer",
      "alternatives": ["Neutral", "Friendly"],
      "required": false
    }
  },
  "decisions": {}
}
```

Run the installed helper from the project root to see the questions and owners.

```bash
python .specify/extensions/sdlc/scripts/readiness.py unread
```

Expect exit 1 and `pending`. Take the empty-state question to the product owner. If they select the message, replace the last field with `"decisions": {"empty": "Show a message"}`. Run the helper again. Expect exit 0 and `ready`, with tone still listed under `advisory`. Align the spec and tasks with the decision before running `specify workflow resume RUN_ID --json`.

A missing file, missing required answer or null required answer stays pending regardless of age. Invalid records stop the check. Use the exact alternative text. If review finds no open questions, record empty objects for both questions and decisions. The checker reads the declared questions only. Reviewers must confirm criterion coverage and who made each decision. It sends no messages and cannot authenticate a decision.

## Run one feature

After [creating the brief](quickstart.md#2-write-a-brief), start from a clean, committed sandbox with the Git extension, the SDLC extension and a configured Copilot CLI. Review the brief first. Spec Kit 1.4.6 dispatches Copilot with automatic tool approval (`--yolo`). Use an isolated project with no sensitive data. The workflow uses Bash-compatible shell syntax.

```bash
unset SDLC_DIGEST SDLC_QA
specify workflow run "$work/toolkit/workflow/workflow.yml" -i feature=unread --json
```

Keep the run ID. The workflow checks for a nonempty brief and asks native specify to link it. After native plan and tasks, the workflow stops for [required decisions](#check-feature-readiness) before implement and converge. Use the 0.2.0 extension and workflow together. Earlier workflow runs retain their original steps. Git feature creation belongs to Spec Kit. If a step fails, inspect the existing feature context and fix the cause before resuming. Avoid starting a second run for the feature.

With no build evidence, expect a failed verify step. Check the brief link and implementation, then obtain the immutable digest from your build and a separate [QA record](evidence.md) using the brief ID as the feature. For a practice run, use the [quickstart approval](quickstart.md#3-check-the-approved-build) for `demo-01` in `qa.json`. Replace `RUN_ID` below with the workflow run ID, which is separate from the QA run ID.

```bash
export SDLC_DIGEST=sha256:dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd
export SDLC_QA="$PWD/qa.json"
specify workflow resume RUN_ID --json
```

If the digest differs, retain the original record and point SDLC_QA at the correct decision for the candidate. Resume the same run on the same branch. A successful comparison does not authorise deployment.

The [compatibility fixture](https://github.com/vishalkhondre/spec-kit-sdlc/blob/main/tests/compatibility/workflow.py) exercises the workflow engine with simulated Copilot dispatch. Live agent behaviour remains unverified.
