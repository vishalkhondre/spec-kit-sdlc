# Install the source bundle

Use a trusted checkout and an isolated copy of your application. The bundle installs the brief and verification extension, the additive brief-link preset and the feature workflow. It leaves Git and the Copilot integration to your existing Spec Kit installation. Installation does not run the workflow.

## Prepare a sandbox

The tested combination uses Linux, Bash, Python 3.12, Git, OpenSSL 3 and uv. The CLI is pinned separately to Spec Kit v1.4.6. The [bundle manifest](https://github.com/vishalkhondre/spec-kit-sdlc/blob/main/bundle/bundle.yml) pins the bundle and extension to 0.3.0, the workflow to 0.2.0 and the preset to 0.1.0. For an existing installation, refresh in a copy and confirm the [readiness helper](commands.md#check-feature-readiness) is present before adopting the new workflow. Independently owned components require separate review. These are development versions. Record the toolkit commit to reproduce your checkout.

```bash
work=$(mktemp -d)
cd "$work"
git clone https://github.com/vishalkhondre/spec-kit-sdlc.git toolkit
git -C toolkit rev-parse HEAD
uv venv tools --python 3.12
source tools/bin/activate
uv pip install PyYAML==6.0.3 git+https://github.com/github/spec-kit.git@0595db95189247d4b8fc913c3a9acb2346d15fd1
specify init reading-list --integration copilot --extension git --script sh --ignore-agent-tools --non-interactive
cd reading-list
git init -b main
```

For an existing project, skip initialization and enter the copy instead. Save a snapshot including untracked files, pending edits and installed components before making changes.

## Validate and install

```bash
helper="$work/toolkit/bundle/local.py"
python "$helper" validate
python "$helper" install
specify bundle list
```

The helper checks IDs and versions, builds three in-memory archives and serves them over HTTPS on loopback. Each invocation supplies temporary catalogs and a temporary certificate to its Spec Kit subprocesses. Expect custom catalog warnings. The helper leaves system trust and project catalog settings alone. Spec Kit may retain local cache entries. A standalone bundle ZIP cannot resolve these unpublished components by itself.

A second install should report three existing components. Try the [brief example](quickstart.md#2-write-a-brief). For the [feature walkthrough](commands.md#run-one-feature), use `specify workflow run sdlc-feature -i feature=unread --json` after reviewing the client permissions.

## Refresh and remove

Review changes in the trusted checkout first. Save edits to managed files separately before refresh. Spec Kit can replace bundle-owned files. Run each operation only when needed.

```bash
python "$helper" refresh
specify bundle remove sdlc
specify bundle list
```

Removal should retain independently installed components and project work. Compare the inventory with your snapshot. Registries, caches, backups and a workflow lock can remain. If validation fails, correct the source or version mismatch before retrying. If installation or refresh fails partway, restore the saved copy before retrying. These operations can partially apply.

The [compatibility checks](compatibility.md) cover same-version refresh. See the [upgrade and rollback matrix](compatibility.md#upgrade-and-rollback) for the separate CLI change.
