# Where readers should start

This is the audit of the 24 pages at [14975a6](https://github.com/vishalkhondre/spec-kit-sdlc/tree/14975a62735d22630ce712249e195e7a443dc9ef). Use it to check the proposed navigation against the original site. The links below point to the files in this checkout. The menu changes belong to [#70](https://github.com/vishalkhondre/spec-kit-sdlc/issues/70).

## Four ways in

| Reader | From the repository | From the site | How they know they are done |
| --- | --- | --- | --- |
| First visit | README → Quickstart | Start here → Quickstart | Create a brief, see a match, then change the digest and see the check fail. |
| Existing Spec Kit user | README → Existing applications | How to → Adopt an existing application | Review the inventory and compare local edits before choosing components. |
| QA reviewer | README → Documentation → QA evidence | Reference → QA evidence → Check results | Identify the failed comparison and ask for evidence for the candidate being tested. |
| Maintainer | README → Compatibility → Upgrade and rollback | How to → Recover an upgrade → Compatibility | Restore the saved tree and confirm hashes, active branch and pending work. |

The first two repository routes already exist. The QA route currently goes through “Understand a failed check” on the homepage. Keep that shortcut. Add the recovery shortcut beside the install links. Someone with a broken upgrade should not have to install again.

## Page inventory

Use the headings below as menu groups. Each row names the primary home for a question. A move changes the menu position only. Paths in the evidence column are relative to the repository root.

### Start here

| Page | Reader’s question | Evidence to check | Action |
| --- | --- | --- | --- |
| [Overview](../docs/index.md) | Would this help my team? | README and extension manifest | Revise the opening and keep the task links. |
| [Quickstart](../docs/quickstart.md) | Can I try one check? | `tests/docs.py` | Keep the short tutorial separate from the full feature. |
| [Adoption](../docs/adoption.md) | Which setup fits my project? | `tests/compatibility/matrix.py` | Revise to link to the tested install and recovery steps. |

### Concepts

| Page | Reader’s question | Evidence to check | Action |
| --- | --- | --- | --- |
| [Architecture](../docs/architecture.md) | What changes when I install this? | `bundle/bundle.yml` and component manifests | Replace prototype language with current ownership and a diagram. |
| [Lifecycle](../docs/lifecycle.md) | What happens after planning? | `workflow/workflow.yml` and the acceptance fixtures | Keep the overview and link the six stages. |
| [Role handoffs](../docs/roles.md) | Who can make this decision? | `.github/skills/sdlc-handoff/SKILL.md` | Move here and distinguish advice from approval. |

Add explanations of briefs, acceptance criteria and build identity here. Keep the record formats under Reference.

### How to

| Page | Reader’s question | Evidence to check | Action |
| --- | --- | --- | --- |
| [Existing applications](../docs/onboarding.md) | How do I protect unfinished work? | `tests/compatibility/onboarding.py` | Revise with before and after examples. |
| [Source bundle](../docs/bundle.md) | How do I install several components? | `bundle/local.py` | Keep installation, refresh and removal together. |
| [Small changes](../docs/small-changes.md) | Does this fix need a new feature? | `changes/check.py` | Revise with a change that grows in scope. |
| [Engineering review](../docs/engineering.md) | How do I report an unverified change? | `skills/report.py` | Keep the review procedure and link to quality checks. |
| [Functional QA and UAT](../docs/acceptance.md) | What needs a retest? | `extension/scripts/acceptance.py` | Revise around the defect, retest and separate business decision. |
| [Release readiness](../docs/release.md) | Can the owner review this build? | `extension/scripts/release.py` | Keep target and rollback checks here. |
| [Production outcomes](../docs/outcomes.md) | Did the change help readers? | `extension/scripts/learn.py` | Keep both observations and link back to the brief. |

Add a symptom index here. Link each symptom to one recovery procedure. Leave the detailed version comparison in Compatibility.

### Reference

| Page | Reader’s question | Evidence to check | Action |
| --- | --- | --- | --- |
| [Commands](../docs/commands.md) | Which command do I run? | `extension/commands/` and scripts | Separate registered commands from standalone checks. |
| [QA evidence](../docs/evidence.md) | Why did the candidate fail? | `extension/scripts/verify.py` | Keep the record format and result codes together. |
| [Quality checks](../docs/quality.md) | Did a check fail or skip? | `quality/check.py` | Keep the report fields and exception rules. |
| [Compatibility](../docs/compatibility.md) | Which versions were tested? | `tests/compatibility/upgrade.py` | Keep version pins, expected differences and recovery here. |

### Examples and experiments

| Page | Reader’s question | Evidence to check | Action |
| --- | --- | --- | --- |
| [Optional references](../docs/references.md) | How can I avoid a duplicate? | `adapters/references.py` | Keep the local example first. |
| [Provider mappings](../docs/mappings.md) | What if the source changed? | `adapters/mappings.py` | Move beside references and label fictional exports. |
| [Agent evaluation](../docs/evaluation.md) | How was selection observed? | `evaluation/observations.json` | Keep the baseline and the limits of the comparison. |
| [Bounded trial](../docs/trial.md) | Why did the trial stop? | `trial/review.json` | Preserve both findings and the stop decision. |

Put the complete reading-list tutorial first in this group. A reader can then branch into optional examples without losing their place.

### Project

| Page | Reader’s question | Evidence to check | Action |
| --- | --- | --- | --- |
| [Roadmap](../docs/roadmap.md) | What has shipped? | Closed issues and the changelog | Revise to distinguish completed work from a published release. |
| [Contributing](../docs/contributing.md) | How do I submit a change? | `.github/workflows/` | Combine with the useful contributor steps from the README. |
| [Changelog](../docs/changelog.md) | What changed since the last release? | Merged PRs and GitHub Releases | Keep the Unreleased section and existing links. |

## Resolve these overlaps first

- [README](../README.md) answers “Should I try this?” Check the command list against `extension/extension.yml`. Remove the empty-repository note and the claim that release and learning are future work. Keep a short example and send readers to Quickstart for setup.
- [Site configuration](../mkdocs.yml) controls the reading order. Replace the flat menu with groups after the pages are ready. Keep the site URL and strict link checks.
- Quickstart and QA evidence currently approve A in qa-17. The longer example records a failed test in that run. Give the short exercise its own identifiers. Preserve the original evidence in historical experiments.
- The bundle guide installs several components. Quickstart installs just the extension and preset. Explain that choice before either installation. Keep the full upgrade rehearsal in Compatibility and link to it from Adoption.
- The old architecture narrative describes proposed commands. Check each step against the workflow. Explain which steps a person performs outside it.

## Protect incoming links

Keep all 24 original paths, including the [public home](https://vishalkhondre.github.io/spec-kit-sdlc/). The README links directly to `commands.md#run-one-feature` and `compatibility.md#upgrade-and-rollback`. The [test instructions](../tests/compatibility/README.md) link to `compatibility.md#run-compatibility-checks`. Keep those fragments and the existing `roadmap/#later-work` alias.

Before reorganising the menu, save the original built page paths and heading IDs. Compare them with the new build. Keep old IDs as anchors where headings change. If a path must move, serve a redirect at the old path and check the destination and fragment in a browser. Repository links are observable. External bookmarks are unknown, so keep even paths with no known inbound links.
