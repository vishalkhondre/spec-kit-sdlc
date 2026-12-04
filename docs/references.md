# Optional references

Keep a project-owned reference even when the team has no hosted tracker. The [unread example](examples/references/unread.json) has four fields. Choose an immutable project-wide `id` of up to 96 characters, starting with a lowercase letter and using lowercase letters, digits, dots and hyphens. Keep it across renames. Give every record a nonblank `owner` and `title`.

| kind | Example ID | Who controls the source |
| --- | --- | --- |
| `work` | `reading-list.unread` | The product owner controls scope and the tracker controls issue state. |
| `document` | `reading-list.design` | The document owner controls content and revisions. Keep the document ID across revisions. |
| `test-run` | `reading-list.qa-18` | QA owns results and the candidate digest. Assign a new ID to each retest. |

The project maintains the association between its ID and the provider. A reservation records intent or an existing link. It grants no approval and never edits the source.

## Try local replay

Run from the toolkit root with Python 3.12. Use a fresh directory for this exercise and one persistent, dedicated ledger per real project.

```bash
sample=$(mktemp -d)
ref=docs/examples/references/unread.json
python adapters/references.py "$ref"
python adapters/references.py "$ref" --reserve "$sample/local.db"
python adapters/references.py "$ref" --reserve "$sample/local.db"
```

Expect `preview`, `reserved`, then `unchanged`. Preview reads the supplied inputs only. The ledger enforces one row per ID. Reuse with changed content, owner or destination exits 2 and preserves the existing row. Review differences with the owner before reconciling. This example has no automated update or deletion path.

## Preview GitHub Issues

Continue in the same shell. This independent example uses a [fictional inventory](examples/references/issues.json) and a separate ledger. It never calls GitHub.

```bash
issues=docs/examples/references/issues.json
python adapters/references.py "$ref" --github-snapshot "$issues"
for attempt in 1 2; do
  python adapters/references.py "$ref" --github-snapshot "$issues" --reserve "$sample/github.db"
done
```

The first command proposes a title and body containing `<!-- sdlc:reading-list.unread -->`. The next two reserve that proposal once. Only work items use this adapter. Supply a complete snapshot with the repository name and all open and closed issues, excluding pull requests. Each issue needs a positive number, state and text body. A matching marker returns the existing issue number, including for a closed issue. Multiple matches stop processing.

If the provider is unavailable, stop the GitHub path. A missing or invalid snapshot exits 2 before reservation. Omit the snapshot to preview locally. Keep existing IDs and retry with a fresh inventory once access returns. Never substitute an empty list for an unavailable service.

A stale snapshot, missing marker or separate ledger can hide a duplicate. Before any manual creation, recheck the live repository and coordinate with the owner. A new match after a proposal requires reconciliation. Do not treat a stored proposal as proof of issue creation. To undo this exercise, discard only its temporary databases.
