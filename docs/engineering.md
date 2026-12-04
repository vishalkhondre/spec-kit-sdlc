# Engineering review

Use the [three optional skills](https://github.com/vishalkhondre/spec-kit-sdlc/tree/main/skills) from a toolkit checkout. Give the relevant SKILL.md to your assistant as instructions. No installation or bundle refresh is needed. Keep the project’s existing feature directory and native Spec Kit commands.

1. **Decide.** Give `sdlc-decide` a question and the active feature path. For example, should a list include read messages? If the specification says unread only, cite the line and check the plan before choosing a filter. Ask the owner to resolve conflicting sources.
2. **Implement.** Give `sdlc-increment` one ready task such as T001. Prove the gap, make the smallest change and rerun the tests. Commit the reviewed scope before handoff.
3. **Review.** Open a new session with `sdlc-review`, a clean candidate checkout, the two commit IDs, feature path, task ID and check locations. Withhold the author’s reasoning. Ask for the whole diff to be checked against both revisions. Keep the report on the PR alongside the commit IDs. Repeat on each revision.

## Try the report checker

Suppose T001 requires filtering out read messages. A candidate that returns all messages fails the mixed-list test. A reviewer would include this finding and set the corresponding check to `failed`.

```json
{"severity":"high","evidence":"inbox.py:2 returns both IDs for one read and one unread message","impact":"Read messages appear in the unread list"}
```

For the corrected sample, run this from the toolkit root. The example creates only temporary inputs. In a project, point the checker at the existing feature directory and pipe in the JSON portion of the review.

```bash
(
sample=$(mktemp -d) || exit 2
trap 'rm -rf "$sample"' EXIT
echo 'Show only unread messages' > "$sample/spec.md"
echo 'Filter by read state' > "$sample/plan.md"
echo '- [x] T001 Filter messages' > "$sample/tasks.md"
python3 skills/report.py "$sample" <<'JSON'
{
  "sources": ["Show only unread messages", "Filter by read state", "- [x] T001 Filter messages"],
  "findings": [],
  "checks": [{"name":"mixed list","status":"passed","detail":"Only the unread ID remained"}],
  "uncertainty": []
}
JSON
)
```

The checker compares the three exact lines with the current spec, plan and task files in order. It prints `no_reported_gaps` (exit 0) for this sample. Findings or failed checks produce `changes_requested` (exit 1). Otherwise, a skipped check such as `{"name":"sync","status":"not_run","detail":"No test account"}` or an open question in `uncertainty` produces `incomplete` (exit 1). Missing sources, stale excerpts, duplicate fields and malformed reports exit 2.

The checker cannot verify the truth of observations, completeness of coverage, revision identity or independence of the session. Reviewers must check those separately. To stop using these skills, omit the instructions. No project migration is required.
