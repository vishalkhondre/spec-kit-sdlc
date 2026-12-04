# Try the reading-list example

Use a disposable directory with Git, Bash, Python 3.11 or later and [uv](https://docs.astral.sh/uv/). The example runs locally after installation. You do not need a Copilot subscription or a live QA service to run the scripts.

## 1. Set up a sandbox

Run these commands in one Bash session. The pinned commit is Spec Kit v1.4.7. The last command in this step leaves you inside a new reading-list project.

```bash
work=$(mktemp -d)
cd "$work"
git clone https://github.com/vishalkhondre/spec-kit-sdlc.git toolkit
uv venv tools --python 3.12
uv pip install --python tools/bin/python git+https://github.com/github/spec-kit.git@d368e78c2a790f0312b09ec599edde34404a1b1d
source tools/bin/activate
specify init reading-list --integration copilot --extension git --script sh --ignore-agent-tools --non-interactive
cd reading-list
git init -b main
specify extension add --dev "$work/toolkit/extension"
specify preset add --dev "$work/toolkit/preset"
```

## 2. Write a brief

```bash
python .specify/extensions/sdlc/scripts/brief.py unread \
  --owner "Reading team" --problem "Readers scan finished books" \
  --outcome "Find unread titles" --scope "Local list only" \
  --measure "Every unread title appears once and no finished titles appear"
cat briefs/unread.md
```

The helper creates one file. A second run with the same ID preserves it and exits with status 1. When you create a native feature specification, fill in its [brief link](commands.md#link-the-brief).

## 3. Check the approved build

This short exercise uses its own test run, `demo-01`. It is separate from the [failed test and retest](acceptance.md#follow-the-defect) in the longer story. Save the fictional approval below in your sandbox. In a real pipeline the candidate digest and the approval must come from separate, trusted sources.

```bash
cat > qa.json <<'JSON'
{"version":1,"feature":"unread","digest":"sha256:dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd","test_run":"demo-01","decision":"approved"}
JSON
python .specify/extensions/sdlc/scripts/verify.py --feature unread \
  --digest sha256:dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd --evidence qa.json
```

Expect `{"matched": true, "reason": "match"}` and exit 0.

## 4. Change only the candidate

```bash
python .specify/extensions/sdlc/scripts/verify.py --feature unread \
  --digest sha256:eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee --evidence qa.json
```

Expect `digest_mismatch` and exit 1. The candidate digest now starts with `sha256:e`. The approval covers the file whose digest starts with `sha256:d`. Keep the original record and ask QA to test the new candidate.

[Explore the delivery lifecycle](lifecycle.md) or [inspect the evidence format](evidence.md).

Maintainers can [run the offline checks or test pinned CLI versions](compatibility.md#run-compatibility-checks) from the toolkit checkout.
