# Choose a path for a small change

Start with a linked issue, the expected behaviour and a reviewer. Agree on the affected files before editing. Use the [feature workflow](commands.md#run-one-feature) if the intended behaviour is new, disputed or uncertain. A small diff alone does not justify fewer checks.

| Path | Eligible change | Evidence to retain |
| --- | --- | --- |
| Documentation | Prose in a plain Markdown guide or the root README. No behavioural, executable, configuration or contract change. | Review of the wording, links and documentation build |
| Bugfix | Restore one previously agreed behaviour with a reproducible failure. No new requirement or interface change. | Native assessment review, failing and passing results for the same test, affected suite and applicable QA, UAT and release checks |

## Restore existing behaviour

In a disposable copy of a Spec Kit project, check `specify extension list` and `specify workflow list`. If absent, install the upstream components from a trusted catalog. Keep independently managed installations intact.

```bash
specify extension add bug --version 1.0.2
specify workflow add bugfix --version 1.0.1
```

Reproduce the failure on the reviewed base. For example, READ-43 reports that the unread filter displays a finished title. Keep the test command and the failing run reference. Review client permissions before starting. Native Copilot dispatch can grant automatic tool approval, so use an isolated project without sensitive data.

```bash
specify workflow run bugfix -i slug=filter -i integration=copilot \
  -i "report=READ-43 finished item shown by test_filter.py" --json
```

Review the assessment at the native pause. If the proposed fix stays within the agreed scope, an authorised reviewer can resume with `specify workflow resume RUN_ID -i bug_review_assessment_verdict=approve --json`. Otherwise reject the assessment and reopen the scope discussion. Retest the same failure on the corrected commit and run the affected suite. If native handling is unavailable, take the full feature path and retain the reproduction.

## Check the reviewed change

Use a clean checkout of the committed candidate. Keep the review record outside the working tree. Substitute the actual issue, reviewer, full Git commit IDs, exact affected paths and evidence references in this example.

```json
{
  "issue": "READ-43",
  "reviewer": "Reading list maintainer",
  "base": "BASE_COMMIT",
  "head": "REVIEWED_COMMIT",
  "route": "bugfix",
  "impact": "restore_existing",
  "paths": ["reading.py"],
  "validation": "suite-42",
  "bug_run": "run-43",
  "reproduction": {
    "test": "python -B test_filter.py",
    "failed_on_base": "failure-41",
    "passed_on_head": "pass-42"
  }
}
```

For a spelling correction, use `"route": "docs"`, `"impact": "prose_only"`, `"paths": ["README.md"]` and the documentation check reference in `validation`. Omit `bug_run` and `reproduction`. Have the reviewer confirm that the change does not alter promised behaviour.

Set `toolkit` to the toolkit checkout, `base` to the independently verified base commit and `record` to the review file. Run from the application root.

```bash
python "$toolkit/changes/check.py" --base "$base" --record "$record"
```

Exit 0 reports the selected route and checks that still apply. Exit 1 reports `full_review` and a reason. Resolve stale evidence, additional files or uncommitted work before reconsidering scope. Deletions, renames and mode changes require full review. The prose route accepts only README.md and Markdown under docs/ and conservatively escalates files containing fences, indented blocks, HTML or front matter. A reviewer must still check meaning, confirm the evidence and enforce project rules. The helper cannot verify external results or approve a merge.

## Reproduce the checks

From the toolkit checkout run `python tests/compatibility/changes.py`. It reproduces a failing filter, tests a correction, exercises a prose change and rejects scope drift. The optional `python tests/compatibility/native_bug.py` uses the catalog and a temporary project with a simulated Copilot client to check the native review pause and dispatch order. It does not run a live model.
