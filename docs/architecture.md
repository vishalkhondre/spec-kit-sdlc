# Extending Spec Kit without a fork

**Proposed design for the first prototype · [Issue #2](https://github.com/vishalkhondre/spec-kit-sdlc/issues/2)**

A team should be able to upgrade GitHub Spec Kit while a feature is in progress. An upstream release should usually require a compatibility run and a version change. If a supported interface changes, adapt this toolkit once and publish a tested combination. Application teams should never have to merge an upstream source tree.

## Ownership

| Owner | Responsibilities | Upgrade rule |
| --- | --- | --- |
| GitHub Spec Kit | CLI, integration scaffolding, Git feature creation, native commands, default templates and scripts | Use public commands and manifests. Do not patch generated files or import internal modules. |
| Delivery extension | Namespaced brief and verification commands, evidence schema and validation script | Version changes to the evidence format explicitly. Reject unknown versions with an actionable error. |
| Delivery preset | An optional link from a specification to its brief | Append one section. Leave the upstream template intact. Check the rendered result for a missing or duplicate link. |
| Delivery workflow | Order native and additional steps and explain where to resume | Reference public command identifiers. Leave branch creation to the upstream Git integration. |
| Delivery bundle | Pin compatible components and install them together | Record the CLI version separately. Bundle installation does not execute the workflow. |
| Application team | Constitution, feature documents, brief, local overrides, configuration and in-progress work | Preserve user edits. Resolve conflicts explicitly. Keep private policy and provider settings in the consuming environment. |
| Project CI and reviewers | Test results, approval decisions, artifact identities and deployment rules | Verify evidence against the candidate in CI. Generated prose cannot authorise a release. |

An extension alone can supply commands, but distributing it with a preset and workflow gives teams one tested installation. A fork would add source merges to every upgrade. A full template replacement would hide upstream improvements even when an upgrade installs cleanly.

## Follow one change

1. A reader wants to filter unread books. The proposed `speckit.sdlc.brief` records the outcome and assigns a stable brief ID before a feature branch exists. It creates no branch. If a brief already exists, ask before changing it.
2. Native `specify` and the Git integration create one feature branch and directory. Link the brief ID using the preset. Use the native feature context rather than guessing the next directory number. An existing project override may mask the preset. Report a missing link instead of editing that override.
3. Use native `clarify` when needed, then `plan`, `tasks`, `implement` and `converge`. Resume incomplete work from the project files. No downstream check should depend on the wording of a generated Markdown heading or the punctuation of a task ID.
4. CI builds A. A reviewer accepts A after test run 17. The proposed `speckit.sdlc.verify` compares the feature, artifact digest, test reference and decision with the release candidate. A matching record passes this check only. For B, require fresh evidence even if the source commit is identical.
5. The command presents the result. CI independently runs the same deterministic check. An unavailable result stays unverified. The deployment system and human approver retain authority.

The first fixture uses fictional records to test matching. It cannot establish who issued an approval. A production integration must retrieve decisions from an authoritative source. No external tracker or live deployment is needed for this experiment.

## Version and upgrade policy

Record the exact CLI tag, integration key and client version, bundle release, component versions, script platform and evidence schema in each test report. Pin the CLI independently of the bundle. Track supported combinations as tested rows. A minimum version declared in a manifest is insufficient evidence of compatibility.

| Run | What to prove |
| --- | --- |
| Clean baseline A with bundle X | The native flow works, the additional commands appear once and both evidence cases behave as expected. |
| Clean candidate B with X | Installation succeeds and upstream changes remain visible. |
| In-place A/X to B/X | Upgrade the CLI, then refresh the selected integration with its manifest-aware upgrade command. Check project edits, pending tasks, branch count and generated commands against the clean candidate. |
| Restore A/X | Restore the saved project state and pinned tools. Re-run the original checks and resume the unfinished task. |

Before the in-place run, use an isolated copy containing the user's pending edits. Record file hashes and the installed component inventory. Keep the original working tree untouched. Test a locally edited managed file separately and expect an explicit conflict. Never force a refresh as the default response.

Stop if a required check disappears, a user edit changes unexpectedly, an approval for A passes for B, or the workflow needs manual repairs. Bundle updates can leave earlier components changed after a later failure. Discard the failed test copy, reconstruct the saved baseline in a clean environment and compare the inventory and project-owned hashes. Do not advertise B until recovery and all required checks pass. If a fix is needed, publish and retest a new bundle version separately.

## Upstream references

- [Extensions](https://github.github.io/spec-kit/extensions/overview.html) and [presets](https://github.github.io/spec-kit/presets/overview.html)
- [Workflows](https://github.github.io/spec-kit/workflows/overview.html) and [bundle ownership](https://github.github.io/spec-kit/bundles/overview.html)
- [Upgrade guide](https://github.github.io/spec-kit/upgrade.html) and [native development workflow](https://github.github.io/spec-kit/quickstart.html)

These are design criteria. Compatibility results belong in the rehearsal report after the tests run.
