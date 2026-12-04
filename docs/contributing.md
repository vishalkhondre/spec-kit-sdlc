# Contributing

Start with the [open issues](https://github.com/vishalkhondre/spec-kit-sdlc/issues). Check dependencies and existing pull requests before opening a branch. Keep each PR focused on one issue.

## Preview the site

From the repository root, use a dedicated Python environment.

```bash
python -m venv .venv-docs
source .venv-docs/bin/activate
python -m pip install -r requirements-docs.txt
python -m mkdocs build --strict
python tests/docs.py
python -m mkdocs serve
```

Open the local address printed by `python -m mkdocs serve`. Edit the Markdown files in `docs/`. To add a page to the menu, list it in `mkdocs.yml`. Commit your Markdown and configuration changes. Leave the generated HTML in `site/` out of the commit.

## Review the writing

Start with the question a colleague would ask. If they want to know why a check failed, give them the reason and the next safe step before explaining how the check works.

| Where | Before | After |
| --- | --- | --- |
| Overview | The toolkit enables traceability across delivery stages. | You can check whether QA approved the build you plan to release. |
| Procedure | Ensure the necessary evidence is available. | Get the build’s SHA-256 digest from your build system. Ask QA for the approval record. |
| Error | Artifact validation failed. | `digest_mismatch` means the build you plan to release differs from the one in the QA record. Leave that record unchanged. Send QA the candidate digest and request a test for that build. |

A digest is a value calculated from a file’s contents. If the file changes, its digest changes. Introduce a term like this where readers first need it. Keep the command, field name and error text exact so they can compare the page with their terminal.

Read the passage aloud. Cut introductions that repeat the heading and closing lines that repeat the answer. Check each claim against the command output or the source record. Ask someone to explain what they would do next and what could go wrong if they skipped it. If they have to guess, revise that step. A writing score cannot answer those questions.

## Before requesting review

1. Update the relevant guide in the same PR as the change. Run the documented example, including a failure case. If no documentation changes are needed, explain why.
2. For user-facing changes, add an entry under **Unreleased** in the [changelog](changelog.md). Link the issue or PR. Include migration steps for changes that require user action.
3. Run the [project quality checks](quality.md), strict build, documentation tests and relevant compatibility checks. Record actual results, remaining limits and rollback steps.
4. Use a [fresh review](engineering.md) to check the diff against the issue. Check the published page and relevant links after merge.

## Publishing a release

Before proposing a tag, follow the [adoption rehearsal and license review](adoption.md#release-review). Keep the release on hold while licensing is unresolved.

Move released entries into a section named for the actual tag and publication date in YYYY-MM-DD format. Leave a fresh Unreleased heading at the top. Cross-link the GitHub release and its compatibility notes. Do not assign a release date to planned work.
