# Reading-list compatibility fixture

For the [CI quickstart](../../docs/compatibility.md#run-compatibility-checks), run `python3 -B tests/compatibility/matrix.py offline` or `python tests/compatibility/matrix.py all` after installing the matrix prerequisites.

Run the individual baselines from the repository root with Python 3.11+, Git, Bash and uv. Each command builds two temporary projects. The CLI source is pinned to the commit behind each tag.

| Release | Copilot integration manifest | Git extension |
| --- | --- | --- |
| v1.4.6 | 1.4.6 | 1.0.9 |
| v1.4.7 | 1.4.7 | 1.0.10 |

```bash
uvx --from git+https://github.com/github/spec-kit.git@0595db95189247d4b8fc913c3a9acb2346d15fd1 specify version
```

To run both checks with separate executables, use a fresh temporary directory.

```bash
work=$(mktemp -d)
uv venv "$work/a"
uv venv "$work/b"
uv pip install --python "$work/a/bin/python" git+https://github.com/github/spec-kit.git@0595db95189247d4b8fc913c3a9acb2346d15fd1
uv pip install --python "$work/b/bin/python" git+https://github.com/github/spec-kit.git@d368e78c2a790f0312b09ec599edde34404a1b1d
python tests/compatibility/baseline.py 1.4.6 --cli "$work/a/bin/specify"
python tests/compatibility/baseline.py 1.4.7 --cli "$work/b/bin/specify"
```

The fixture explicitly initialises Git, uses the bundled Git extension to create one branch and the native feature script to create one spec. It seeds a working filter, a pending UI task and an uncommitted requirement. Both runs must match [the recorded snapshot](expected.json), including the five project-owned SHA-256 hashes, two local branches and one edited file. Timestamps and generated integration files are excluded from the hashes.

For a negative control, select 1.4.7 with the 1.4.6 executable. Expect a version error. Investigate any unexpected hash change before updating the reference.

These checks cover Copilot scaffolding on Linux with Bash. They do not run an AI client, exercise a delivery bundle or establish upgrade compatibility.

Run `python tests/compatibility/workflow.py` with Spec Kit 1.4.6 on PATH on Linux. A temporary Copilot stand-in logs dispatch and invokes the bundled Git and feature scripts. The real workflow engine handles failure and resume. The fixture checks branch and directory counts, pending edits and missing or mismatched evidence. It does not generate a plan or implementation with a live client.

For the [source bundle](../../docs/bundle.md), put Spec Kit 1.4.6, Python with PyYAML and OpenSSL 3 on PATH. Run `python tests/compatibility/bundle.py`. It uses temporary local HTTPS catalogs and compares file hashes through install, repeat install, refresh and removal. It also rejects a mismatched pin and checks that an independently installed extension keeps its local edit. No remote catalog, published release or live model is involved.

With both environments above and the source bundle prerequisites, run `python tests/compatibility/upgrade.py "$work/a/bin/specify" "$work/b/bin/specify"`. Use the executable paths inside the environments. The [matrix](../../docs/compatibility.md#upgrade-and-rollback) records the expected Git skill differences, conflict and snapshot restore. The fixture works only in temporary copies.
