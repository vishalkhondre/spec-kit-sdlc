# Provider mappings

These small fictional exports show how to preserve a source system's decisions when preparing [local references](references.md). They use simplified field names. They require no account, service or credentials.

| Export | Stable reference | Source authority |
| --- | --- | --- |
| [Jira story](examples/mappings/jira.json) | `jira.read-42` from key READ-42 | The issue owner maintains summary, assignee and state in Jira. |
| [Confluence page](examples/mappings/confluence.json) | `confluence.302` from page ID 302 | The page maintainer controls title, content and revision. Version 5 keeps the same reference. |
| [Test run](examples/mappings/tests.json) | `tests.qa-18` from run ID qa-18 | QA owns the build digest and individual results. Use a new ID for a retest. |

These IDs assume one provider instance per project and immutable fixture keys. For a live system, scope IDs by instance and use an immutable internal ID when a display key can change. Preserve existing associations. A test result alone cannot grant [business acceptance](acceptance.md).

## Reproduce a round trip

From the toolkit root run the following in Bash. The original represents a trusted export captured before editing. The current export comes from the provider and the working copy uses the same export shape. Here all three start with identical data.

```bash
fixtures=docs/examples/mappings
for provider in jira confluence tests; do
  file="$fixtures/$provider.json"
  python adapters/mappings.py "$provider" "$file" --current "$file" --copy "$file"
done
```

Exit 0 returns the local reference, provider details and reconstructed fields under `restored`. Compare JSON values, including the original case of the source ID. Formatting can differ. No command writes to a provider or input file.

## Handle a conflict

Continue in the same shell. The two checks below each return exit 1. They simulate a newer page and a missing result in a working copy.

```bash
(
  tmp=$(mktemp -d) || exit 2
  trap 'rm -rf "$tmp"' EXIT
  page="$fixtures/confluence.json"
  run="$fixtures/tests.json"
  sed 's/"version": 4/"version": 5/' "$page" > "$tmp/current.json"
  python adapters/mappings.py confluence "$page" --current "$tmp/current.json" --copy "$page" || test "$?" = 1
  sed 's/, "TC-02": "pass"//' "$run" > "$tmp/copy.json"
  python adapters/mappings.py tests "$run" --current "$run" --copy "$tmp/copy.json" || test "$?" = 1
)
```

- `conflict` identifies which sides differ from the original. Even edits with the same revision or matching edits on both sides require review. Ask the source owner to reconcile in the provider and export a new baseline. Never pick a winner by timestamp.
- `missing_result` takes priority if a valid result map lost any original test ID. Stop and ask QA to recover the evidence. Never infer a pass. The comparison cannot detect omissions already present in the original.
- Exit 2 means malformed or unavailable input, including unknown fields or invalid result values. Correct the export before retrying.

Only unchanged records produce reconstructed output. The exercise cannot verify who created an export or whether it is current.
