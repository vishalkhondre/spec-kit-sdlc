# Spec Kit SDLC

Spec Kit SDLC is a community project for teams that use [GitHub Spec Kit](https://github.com/github/spec-kit) and want to follow a feature from the original request through testing, release and feedback.

[Documentation](https://vishalkhondre.github.io/spec-kit-sdlc/) · [Quickstart](docs/quickstart.md) · [Adoption guide](docs/adoption.md) · [Compatibility](docs/compatibility.md) · [Changelog](docs/changelog.md)

**Developer preview.** Try the extension, preset and [feature workflow](docs/commands.md#run-one-feature) from source. Try the [source bundle](docs/bundle.md) before a packaged release is available. Follow the [issue backlog](https://github.com/vishalkhondre/spec-kit-sdlc/issues) for progress.

For an existing project, [record current behaviour](docs/onboarding.md) before writing a change request.

## The first experiment

A reader asks to filter a reading list by unread books. We capture the intended outcome in a brief, link it to the feature specification and use the standard Spec Kit workflow to implement the change.

QA approves build A. A later change produces build B. Can the team tell which build was tested before it releases anything? The verification step accepts the approval for A only when A is the candidate. A missing record or a different artifact digest must stop the check and explain why.

The [upgrade rehearsal](docs/compatibility.md#upgrade-and-rollback) preserved pending work through a CLI change, Copilot refresh and rollback. The Git extension stayed at its installed version.

## Scope

- Extend Spec Kit through its public interfaces. Leave its core commands, branch creation and source code upstream.
- Keep the basic workflow usable without a particular tracker, cloud provider or company policy. Use fictional examples and keep private configuration downstream.
- Start with a brief, a link to the specification and a build verification check. Later work covers release decisions and learning from production.

The project will not replace a team's CI system, grant approval on behalf of a reviewer or promise compatibility with untested releases.

## How we work

1. Pick the lowest-numbered open issue whose dependencies are complete. Check for an active branch or pull request first. Keep one item active.
2. Read its acceptance criteria and identify the test that would demonstrate success. Use a branch named `issue-<number>-<short-description>`.
3. Make the smallest change that satisfies the issue. Run the listed checks, including a relevant failure case for executable changes.
4. Update the [documentation](docs/contributing.md) and examples in the same PR. Record user-facing changes under [Unreleased](docs/changelog.md). Run the strict site build and documentation tests.
5. Open a linked pull request with the change, evidence, limitations and rollback steps. Review the diff against every criterion. Keep the issue open while the pull request awaits review.
6. After merge, verify the default branch and affected published pages, record the evidence and close the issue if it is still open. Repeat from step 1.

If blocked, record the exact blocker and what would resolve it. Pause dependent work. Resume the same issue when the blocker clears. Keep unverified checks visible.

The initial README establishes the default branch in the empty repository. Subsequent changes follow the pull request process above.
