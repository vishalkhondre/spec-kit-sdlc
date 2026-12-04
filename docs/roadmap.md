# Roadmap

The [issue backlog](https://github.com/vishalkhondre/spec-kit-sdlc/issues) tracks acceptance criteria and dependencies. The [changelog](changelog.md) records what has already landed.

## First milestone

Prove that a feature can survive an upstream upgrade. Three questions guide the work.

1. Can the [feature workflow](https://github.com/vishalkhondre/spec-kit-sdlc/issues/7) resume after the wrong build fails verification?
2. Can a team [install and remove the bundle](https://github.com/vishalkhondre/spec-kit-sdlc/issues/8) without losing local work?
3. Can a maintainer [upgrade and roll back](https://github.com/vishalkhondre/spec-kit-sdlc/issues/9) and [repeat the checks in CI](https://github.com/vishalkhondre/spec-kit-sdlc/issues/10)?

<a id="later-work"></a>

## Delivery scope

| Area | Scope |
| --- | --- |
| Delivery | Decisions, existing applications, QA, UAT, releases, production feedback and small fixes. Issues 11–16. |
| Engineering | Executable quality checks, review skills, role guidance and behavioural evaluations. Issues 17–20. |
| Integrations | Optional issue tracking, documentation and test record adapters. Issues 21–22. |
| Automation | A bounded agent experiment with explicit human decisions. Issue 23. |
| Release | A reproducible [installation, upgrade and recovery guide](adoption.md). [Issue 24](https://github.com/vishalkhondre/spec-kit-sdlc/issues/24). |

See the [adoption guide](adoption.md) for the current release decision. New integrations must leave the local example usable.
