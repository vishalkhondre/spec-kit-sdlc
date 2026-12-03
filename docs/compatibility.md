# Compatibility

The first checks exercise two fresh installations on Linux using Bash, Python 3.12 and Git. The Copilot column identifies the generated integration manifest. No live model session was used.

| Spec Kit CLI | Copilot manifest | Git extension | Baseline, brief, preset and verification |
| --- | --- | --- | --- |
| v1.4.6 | 1.4.6 | 1.0.9 | Passed |
| v1.4.7 | 1.4.7 | 1.0.10 | Passed |

## What passed

- Each version created two independent reading-list projects. The five project-owned file hashes, two branches and one uncommitted edit matched the recorded snapshot.
- Repeating the brief command preserved existing work. Invalid arguments failed.
- The preset retained the native template. Removing and reinstalling it produced one link section. A local template override retained priority.
- The evidence checker passed 15 cases per version, including mismatched builds, malformed records and missing decisions.

[Reproduce the baseline](https://github.com/vishalkhondre/spec-kit-sdlc/tree/main/tests/compatibility) using the pinned upstream commits. Run the sibling scripts `brief.py`, `preset.py` and `verify.py` with the same version and CLI arguments.

## Source bundle

On v1.4.6, [bundle installation](bundle.md), repeat installation, same-version refresh and removal passed in clean and existing projects. File counts before installation, after installation and after removal were 55 → 65 → 55 and 70 → 73 → 70. Original content hashes matched, including a pending specification edit and an independently installed extension with a local change. Counts exclude Git internals, registries, the workflow lock, caches and backups. The test checks bundle removal and extension ownership separately. A changed component pin failed before installation.

## Limits

Fresh installations do not establish that an upgrade will preserve work in progress. The [upgrade rehearsal](https://github.com/vishalkhondre/spec-kit-sdlc/issues/9) will compare a clean candidate with an upgraded project and test rollback. Other clients, operating systems and release combinations remain unverified.
