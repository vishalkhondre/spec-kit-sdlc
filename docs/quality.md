# Project quality checks

The [Compatibility workflow](https://github.com/vishalkhondre/spec-kit-sdlc/actions/workflows/compatibility.yml) runs a separate `quality` job on pull requests and manual runs. From a checkout with Python 3.12 and Git, run both rules with the same command.

```bash
python3 -I -S -B quality/check.py
```

The report names the commit under test. The checker reads Git blobs at HEAD, including the checkout's merge commit on a pull request. Staged and working-tree edits are outside that snapshot. Commit a correction on your branch before checking it again.

| Rule and owner | Threshold | Run one rule |
| --- | --- | --- |
| `python-syntax` · Engineering maintainer | Zero committed `.py` files that fail compilation with the running interpreter | `python3 -I -S -B quality/check.py --rule python-syntax` |
| `json-records` · Evidence maintainer | Zero committed `.json` files with invalid UTF-8, invalid JSON, duplicate keys at any depth or nonstandard constants such as NaN | `python3 -I -S -B quality/check.py --rule json-records` |

These are project ownership roles. Assign them to named reviewers when adopting the checks. Compilation never imports or executes the inspected modules. The JSON check covers syntax and unique keys. Use the [compatibility fixtures](compatibility.md#run-compatibility-checks) to check behaviour and evidence semantics.

## Read the report

- `passed` means the rule checked every matching file without a violation.
- `failed` lists violations by path and reason. Correct the files or request a documented exception from the owner.
- `unavailable` means the check could not establish a result. Restore the tool or input and rerun. Missing Git, unreadable blobs, matching symlinks and an empty rule scope are examples.
- `excepted` reports a violation alongside its matching approval. It remains distinguishable from a clean pass.

Exit 1 means at least one unexcepted violation. Exit 2 takes precedence if any rule is unavailable. Exit 0 requires only passed or excepted rules. A missing interpreter cannot produce a report and fails the CI step. Never infer success from a missing report.

## Review exceptions

The default CI job accepts no exception file from the pull request. For an independent review, obtain an approved record from the rule owner. Store it outside the checkout and pass its path with `--exceptions`. The checker validates the record's scope and dates. The reviewer remains responsible for authenticating the decision in the original system.

```json
[
  {
    "rule": "json-records",
    "path": "fixtures/legacy.json",
    "commit": "REPLACE_WITH_FULL_REVIEWED_COMMIT",
    "approver": "Evidence maintainer",
    "reference": "REVIEW-17",
    "reason": "Preserve a known invalid sample until its migration test is replaced.",
    "expires": "REPLACE_WITH_YYYY-MM-DD",
    "decision": "approved"
  }
]
```

Use the exact repository-relative path and commit. Expiry is inclusive through the stated UTC date. An exception applies only to a violation of that rule on that file. It cannot excuse an unavailable tool. A stale commit, expiry, duplicate approval or unapproved decision makes the supplied evidence unusable. A local report does not change branch protections or the hosted result.

Run `python3 tests/compatibility/quality.py` to exercise both rules in a disposable repository. It checks passing files, a syntax error, duplicate keys, missing Git and scoped approvals.
