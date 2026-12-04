---
title: Spec Kit SDLC
hide:
  - toc
---

<div class="intro" markdown>

Spec Kit SDLC · **Developer preview**

# Which build did QA approve?

A reader filters out finished books. When the list is empty, build A shows a blank screen. A developer fixes it in build B. How do we know which build passed?

[Try the example](quickstart.md){ .md-button }

</div>

**QA approved build B after a retest.** [Follow the defect](acceptance.md#follow-the-defect) or try a separate match and mismatch in the quickstart. Spec Kit SDLC adds a short brief, a link from the feature specification and a check that compares the release candidate with the build QA accepted.

[GitHub Spec Kit](https://github.com/github/spec-kit) still manages the feature branch, specification, plan, tasks and implementation. You can try the additional commands from source. You can also [install the source bundle](bundle.md).

## Choose a starting point

| I want to… | Start here |
| --- | --- |
| Run the example on my machine | [Quickstart](quickstart.md) |
| Document an existing application | [Onboarding workflow](onboarding.md) |
| Correct a regression or edit prose | [Small changes](small-changes.md) |
| See how a feature moves between people | [Delivery lifecycle](lifecycle.md) |
| Understand a failed check | [Command reference](commands.md) and [QA evidence](evidence.md) |
| Check my Spec Kit version | [Compatibility](compatibility.md) |
| Understand the design or contribute | [Architecture](architecture.md) and [Contributing](contributing.md) |
| See what changed and what comes next | [Changelog](changelog.md) and [Roadmap](roadmap.md) |

The check compares records. Your team still decides who can approve a build, where evidence comes from and when to deploy.
