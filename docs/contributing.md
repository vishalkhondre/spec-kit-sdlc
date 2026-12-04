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

Open the local address printed by MkDocs. Edit Markdown in `docs/` and update `mkdocs.yml` when adding navigation entries. Generated HTML stays out of the source branch.

## Before requesting review

1. Update the relevant guide in the same PR as the change. Run the documented example, including a failure case. If no documentation changes are needed, explain why.
2. For user-facing changes, add an entry under **Unreleased** in the [changelog](changelog.md). Link the issue or PR. Include migration steps for changes that require user action.
3. Run the [project quality checks](quality.md), strict build, documentation tests and relevant compatibility checks. Record actual results, remaining limits and rollback steps.
4. Use a [fresh review](engineering.md) to check the diff against the issue. Check the published page and relevant links after merge.

## Publishing a release

Before proposing a tag, follow the [adoption rehearsal and license review](adoption.md#release-review). Keep the release on hold while licensing is unresolved.

Move released entries into a section named for the actual tag and publication date in YYYY-MM-DD format. Leave a fresh Unreleased heading at the top. Cross-link the GitHub release and its compatibility notes. Do not assign a release date to planned work.
