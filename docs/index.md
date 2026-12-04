---
title: Spec Kit SDLC
hide:
  - toc
---

<div class="intro" markdown>

Spec Kit SDLC · **Developer preview**

# The build changed. Does QA’s approval still apply?

**No.** If the contents changed, the old approval covers only the build QA tested. Keep that record and ask QA to test the new build.

</div>

In the [reading-list example](acceptance.md#follow-the-defect), build A showed a blank screen when every book was finished. QA approved build B after the fix. If someone rebuilds the app, Spec Kit SDLC can compare the new file’s fingerprint (its SHA-256 digest) with the one QA recorded for B. [See what to do if they differ](commands.md#interpret-the-result) and [which records to trust](evidence.md).

## When would I use this?

[GitHub Spec Kit](https://github.com/github/spec-kit) may be enough if you want to write a specification, plan the work and turn tasks into code. Spec Kit SDLC extends it without changing Spec Kit itself.

Use the toolkit when you also need to explain why a feature matters, which build passed and what happened after release. For example, the [original brief](lifecycle.md#what-if-every-book-has-been-read) says readers should find their next book. A passing test tells you the message appeared. You still need to [check whether readers understood it](lifecycle.md#did-the-message-help).

## Choose a starting point

**Developer preview.** You run the scripts from source. The quickstart uses fictional records to simulate a match and a mismatch. It never contacts a live QA service. Your team supplies trusted records and decides whether to deploy. [Check the upgrade limits](compatibility.md#limits) before changing an existing project.

[Try the example](quickstart.md){ .md-button }

Already using Spec Kit? [Document the application in a copy of your project](onboarding.md) or [try the source bundle in a sandbox](bundle.md).

## Questions by role

- **Product** · [How do I check whether the change helped?](outcomes.md)
- **Architecture** · [Which files belong to our project and which can Spec Kit replace?](architecture.md#ownership)
- **Development** · [Which decisions do I need before I start coding?](commands.md#check-feature-readiness)
- **QA** · [How do I link a failed test to its retest?](acceptance.md#follow-the-defect)
- **Release and operations** · [What should we check before relying on a rollback plan?](release.md)

For a smaller fix, see [small changes](small-changes.md). To improve the toolkit, read the [contributing guide](contributing.md), [changelog](changelog.md) and [roadmap](roadmap.md).
