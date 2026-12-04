# Compatibility

The first checks exercise two fresh installations on Linux using Bash, Python 3.12 and Git. The Copilot column identifies the generated integration manifest. No live model session was used.

| Spec Kit CLI | Copilot manifest | Git extension | Baseline, onboarding, brief, preset and verification |
| --- | --- | --- | --- |
| v1.4.6 | 1.4.6 | 1.0.9 | Passed |
| v1.4.7 | 1.4.7 | 1.0.10 | Passed |

## Run compatibility checks

From the repository root, use Python 3.12 for the offline checks. These run the source helpers against disposable files, including [small-change scope checks](small-changes.md), onboarding reruns, brief retries, required and advisory decisions, invalid input, 15 QA cases, [functional acceptance](acceptance.md), [release readiness](release.md) and [production outcomes](outcomes.md). They need no Spec Kit installation or package downloads.

```bash
python3 -B tests/compatibility/matrix.py offline
```

The [Compatibility workflow](https://github.com/vishalkhondre/spec-kit-sdlc/actions/workflows/compatibility.yml) runs that check and the [project quality checks](quality.md) on pull requests. For CLI evidence, choose **Run workflow** on the reviewed branch and select **1.4.6**, **1.4.7** or **all**. The selected checks run sequentially and stop on the first failure.

| Selection | Coverage |
| --- | --- |
| 1.4.6 | Baseline, onboarding, brief, preset, verification, release readiness, production outcomes, bundle lifecycle and simulated Copilot workflow |
| 1.4.7 | Baseline, onboarding, brief, preset, verification, release readiness and production outcomes |
| all | Both rows and the [upgrade and recovery rehearsal](#upgrade-and-rollback) |

To reproduce the manual run locally, use Linux, Bash, Git, OpenSSL 3 and Python 3.12. Start in a disposable environment with uv 0.13.9 and PyYAML 6.0.3. The runner downloads the pinned CLI sources and dependencies into temporary environments. It leaves existing Spec Kit installations alone. Package caches may persist.

```bash
python tests/compatibility/matrix.py all
```

Replace `all` with a listed version for one row. Only a zero exit and the final `PASS selected matrix` line establish that the selected checks completed. Retain the tested commit, selection and log. A passing offline check alone provides no CLI compatibility evidence.

For a deliberate failure, run `python tests/compatibility/matrix.py 9.9.9`. Expect exit 2 before setup. To check a real version mismatch, follow the [two-environment setup](https://github.com/vishalkhondre/spec-kit-sdlc/blob/main/tests/compatibility/README.md) and run `python tests/compatibility/baseline.py 1.4.7 --cli "$work/a/bin/specify"`. The 1.4.6 executable should fail the integration or Git extension check. Treat any failed or skipped combination as unverified. The workflow does not publish releases or exercise a live AI client.

## What passed

- Each version created two independent reading-list projects. The five project-owned file hashes, two branches and one uncommitted edit matched the recorded snapshot.
- Repeating the brief command preserved existing work. Invalid arguments failed.
- The preset retained the native template. Removing and reinstalling it produced one link section. A local template override retained priority.
- The evidence checker passed 15 cases per version, including mismatched builds, malformed records and missing decisions.

[Reproduce the baseline](https://github.com/vishalkhondre/spec-kit-sdlc/tree/main/tests/compatibility) using the pinned upstream commits. Run the sibling scripts `brief.py`, `preset.py` and `verify.py` with the same version and CLI arguments.

## Source bundle

On v1.4.6, [bundle installation](bundle.md), repeat installation, same-version refresh and removal passed in clean and existing projects. File counts before installation, after installation and after removal were 55 → 73 → 55 and 80 → 83 → 80. Original content hashes matched, including a pending specification edit and an independently installed extension with a local change. Counts exclude Git internals, registries, the workflow lock, Python bytecode caches, catalog caches and backups. The test checks bundle removal and extension ownership separately. A changed component pin failed before installation.

## Upgrade and rollback

The reading-list feature survived a CLI change and a separate Copilot integration refresh. The refreshed project retained its Git extension. A clean installation of the newer CLI selected a newer Git extension.

| Project | CLI | Copilot manifest | Git extension | Generated skills | Result |
| --- | --- | --- | --- | --- | --- |
| Fresh A | 1.4.6 | 1.4.6 | 1.0.9 | 18 | Baseline |
| Fresh B | 1.4.7 | 1.4.7 | 1.0.10 | 18 | Comparison |
| A with B executable only | 1.4.7 | 1.4.6 | 1.0.9 | 18 | Project unchanged |
| A after Copilot refresh | 1.4.7 | 1.4.7 | 1.0.9 | 18 | Five Git skills differ from B |
| Restored A | 1.4.6 | 1.4.6 | 1.0.9 | 18 | Saved file hashes restored |

All rows use the same [source bundle](bundle.md) with bundle and extension 0.5.0, workflow 0.2.0 and preset 0.1.0. The [earlier rehearsal](https://github.com/vishalkhondre/spec-kit-sdlc/tree/1aa2c4c0c328a5ae0f801949ee225b848af759aa) used 0.1.0 throughout. Testing used Python 3.12 on Linux with Bash, OpenSSL 3 and PyYAML 6.0.3.

The refresh changed nine native skills from A (analyze, checklist, clarify, constitution, converge, implement, plan, specify and tasks). Compared with fresh B, only the Git skills for commit, feature, initialize, remote and validate differed. All four SDLC skills and the three installed component trees retained their hashes. The constitution, implementation, plan, pending task and edited specification matched across the projects. Git retained main and the active 001-unread branch, with one feature directory. In this isolated upgrade experiment, the installed verifier accepted its own sample approval and rejected the changed digest in both fresh projects, after refresh and after restore.

### Reproduce the comparison

From the toolkit root, use Python with PyYAML and the two isolated [CLI environments](https://github.com/vishalkhondre/spec-kit-sdlc/blob/main/tests/compatibility/README.md). The upstream commits are [0595db9](https://github.com/github/spec-kit/commit/0595db95189247d4b8fc913c3a9acb2346d15fd1) and [d368e78](https://github.com/github/spec-kit/commit/d368e78c2a790f0312b09ec599edde34404a1b1d).

```bash
python tests/compatibility/upgrade.py "$work/a/bin/specify" "$work/b/bin/specify"
```

The fixture creates temporary projects and installs each bundle with the corresponding CLI on PATH. In a copy of A it runs `"$work/b/bin/specify" version` and checks the saved project before running `"$work/b/bin/specify" integration upgrade copilot`. Compare the resulting files with fresh B before accepting the change. The CLI switch alone leaves the integration untouched.

### Conflict and recovery

In a separate copy, editing `.github/skills/speckit-plan/SKILL.md` made the refresh exit unsuccessfully and identify that file. The local edit survived. Review the change manually before retrying. Avoid forcing a refresh.

If an operation stops after changing some files, set the affected tree aside, retain its diagnostics and recover any new user edits separately. Restore the complete pre-upgrade copy, including Git metadata, untracked files and Spec Kit registries, at the working path. Select the original CLI, compare hashes, inspect `specify bundle list` and check the active branch and pending work before resuming. The fixture rehearses this restore after a successful refresh and rechecks the reading filter. It does not inject a mid-write crash.

## Limits

The rehearsal covers CLI and integration files, local Git operations and fictional QA records. Live Copilot sessions, a Git extension upgrade in place, other platforms and other version combinations remain unverified.
