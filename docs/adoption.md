# Adoption guide

**Developer preview.** The reading-list rehearsal covers a specific source checkout and two upstream versions. Keep a stable release on hold until the maintainer records the licensing decision and reviews distribution terms. No release tag or release date is assigned here.

## Choose a starting point

| Situation | First step | Check before continuing |
| --- | --- | --- |
| New project | Follow the [quickstart](quickstart.md) in a disposable directory. | Write a brief, accept the matching QA record and reject the changed digest. |
| Existing application | [Inventory the application](onboarding.md) in a copy. | Resolve ownership questions and compare local edits before adding components. |
| Team adopting the workflow | Install the [source bundle](bundle.md) in an isolated project. | Confirm component versions, link the brief and supply a [readiness decision](commands.md#check-feature-readiness) before implementation. |
| Team with existing trackers | Preview [references](references.md) and compare [exports](mappings.md). | Reconcile conflicts with source owners. These examples have no live provider connection. |

## Rehearse the candidate

Use Linux with Bash, Git, Python 3.12, OpenSSL 3, uv 0.13.9 and PyYAML 6.0.3. The commands below pin the toolkit **before this documentation change**. Run them in a fresh directory with access to GitHub and the Python package index. The matrix creates temporary projects and isolated CLI environments. It does not upgrade your application.

```bash
git clone https://github.com/vishalkhondre/spec-kit-sdlc.git toolkit
cd toolkit
git switch --detach a9575f30eaf47c48d02b0f37f4b9e6bdb4e990a1
python3 -B tests/compatibility/matrix.py offline
python tests/compatibility/matrix.py all
```

Check both exit codes. The full run must print `Restored A and verified pending feature` and `PASS selected matrix: 1.4.6, 1.4.7`. An offline pass alone cannot establish install or recovery coverage. Run `python tests/compatibility/matrix.py 9.9.9` separately and expect exit 2. Retain the revision, environment versions, results and deviations with your review.

## Know what was tested

The 4 December 2026 rehearsal passed on Linux with Python 3.12.16, Git 2.56.1 and OpenSSL 3.5.9. The refreshed project kept 18 generated skills. Five Git skills differed from a fresh 1.4.7 project. An edit to the generated planning skill blocked refresh as expected. Restoring the saved project recovered its hashes and pending feature.

| Surface | Evidence and limits |
| --- | --- |
| Spec Kit 1.4.6 and 1.4.7 | [Pinned CLI matrix](compatibility.md) on Linux with Bash. Fresh projects use Git extension 1.0.9 and 1.0.10 respectively. Bundle lifecycle and simulated workflow dispatch run on 1.4.6. |
| Copilot | Generated integration files and refresh checked. The [role skill](roles.md) was listed by Copilot CLI 1.0.120. Live model behaviour remains unverified. |
| Claude Code web | [Prompted selection](evaluation.md) and a [bounded trial](trial.md) used Opus 5.5 Medium. No native Claude Code installation, automatic discovery or cross-client equivalence is established. |
| Other combinations | Windows, macOS, PowerShell, other clients and other CLI releases remain unverified. The bundle's version range is a constraint, not test coverage. |

## Migrate and recover

1. Keep the original CLI available. Save a complete copy including Git metadata, untracked edits, component registries and local overrides. Record the active branch, task state, hashes and `specify bundle list`.
2. Rehearse in a second copy. For this baseline use bundle and extension 0.5.0, workflow 0.2.0 and preset 0.1.0. Review the [bundle refresh steps](bundle.md#refresh-and-remove) for older components. Preserve separately owned files. A cross-version bundle migration has not been verified.
3. Switch from CLI 1.4.6 to 1.4.7. Confirm that switching executables alone leaves project files unchanged. Run `specify integration upgrade copilot` with the new executable. Stop on a locally edited generated file. Never force the refresh.
4. Compare against [the expected differences](compatibility.md#upgrade-and-rollback). The refreshed project retains Git extension 1.0.9. Check the pending task, edited spec, branch, brief link and both matching and mismatched QA evidence.
5. On a mismatch, set the changed copy aside. Recover any new edits separately. Restore the full snapshot at its original path, select 1.4.6, repeat the inventory and evidence checks and compare hashes before resuming. The rehearsal restores a successful refresh and checks a refused edit conflict. It does not simulate a crash during writes.

## Release review

The [bundle manifest](https://github.com/vishalkhondre/spec-kit-sdlc/blob/a9575f30eaf47c48d02b0f37f4b9e6bdb4e990a1/bundle/bundle.yml) records `NOASSERTION`. The reviewed toolkit tree has no top-level license file. Confirm the project's license, relevant third-party notices and permission to distribute each component before packaging. Keep upstream terms separate from the toolkit decision.

Follow the [contribution checklist](contributing.md) and review [Unreleased](changelog.md) against the proposed tag, including migration steps, failed experiments and untested clients. Publish only after a separate maintainer decision. Use the actual publication date for release notes.
