"""Exercise real workflow dispatch with a local Copilot stand-in on Linux."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

from baseline import run

ROOT = Path(__file__).resolve().parents[2]
FLOW = ROOT / "workflow/workflow.yml"
DIGEST = "sha256:" + "a" * 64


def walk(tmp, retry):
    root = tmp / "books"
    run(tmp, "specify", "init", "books", "--integration", "copilot", "--extension",
        "git", "--script", "sh", "--ignore-agent-tools", "--non-interactive")
    run(root, "specify", "extension", "add", "--dev", str(ROOT / "extension"))
    run(root, "git", "init", "-q", "-b", "main")
    run(root, "git", "add", ".")
    run(root, "git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
        "commit", "-qm", "Start")
    stub = tmp / "copilot"
    stub.write_text("""#!/bin/bash
set -eu
echo "${2%% *}" >> calls
if [[ "$2" == /speckit-specify* ]]; then
  bash .specify/extensions/git/scripts/bash/create-new-feature-branch.sh --number 1 --short-name unread Unread
  bash .specify/scripts/bash/create-new-feature.sh --number 1 --short-name unread Unread
fi
echo done
""")
    stub.chmod(0o755)
    env = dict(os.environ, PATH=f"{tmp}:{os.environ['PATH']}", SDLC_DIGEST=DIGEST,
               SDLC_QA="qa.json")

    def execute(*args):
        result = subprocess.run(["specify", "workflow", *args, "--json"], cwd=root,
                                env=env, text=True, capture_output=True)
        return json.loads(result.stdout)

    start = ("run", str(FLOW), "-i", "feature=unread")
    blocked = execute(*start)
    assert blocked["status"] == "failed" and blocked["current_step_id"] == "brief"
    assert not (root / "calls").exists()
    run(root, "python", ".specify/extensions/sdlc/scripts/brief.py", "unread",
        "--owner", "Readers", "--problem", "Long list", "--outcome", "Find books",
        "--scope", "Local", "--measure", "All unread books visible")
    decisions = root / "decisions/unread.json"
    decisions.parent.mkdir()
    question = dict(criterion="AC-2", question="What if none remain?", owner="Product",
                    alternatives=["Show a message", "Hide the list"], required=True)
    review = dict(version=1, feature="unread", questions={"empty": question}, decisions={})
    if retry:
        decisions.write_text(json.dumps(review))
        state = execute("resume", blocked["run_id"])
        assert state["status"] == "failed" and state["current_step_id"] == "readiness", state
        assert "/speckit-implement" not in (root / "calls").read_text()
    review["decisions"]["empty"] = "Show a message"
    decisions.write_text(json.dumps(review))
    qa = root / "qa.json"
    record = dict(version=1, feature="unread", digest=DIGEST, decision="approved", test_run="workflow-sample")
    if retry:
        state = execute("resume", blocked["run_id"])
        assert state["status"] == "failed" and state["current_step_id"] == "verify", state
        spec = root / "specs/001-unread/spec.md"
        spec.write_text("Pending local edit")
        (root / "wrong.json").write_text(json.dumps(dict(record, digest="sha256:" + "b" * 64)))
        env["SDLC_QA"] = "wrong.json"
        state = execute("resume", blocked["run_id"])
        assert state["status"] == "failed" and state["current_step_id"] == "verify", state
        env["SDLC_QA"] = "qa.json"
    qa.write_text(json.dumps(record))
    state = execute("resume", blocked["run_id"]) if retry else execute(*start)
    assert state["status"] == "completed", state
    if retry:
        assert spec.read_text() == "Pending local edit"
    assert (root / "calls").read_text().splitlines() == [
        "/speckit-" + name for name in ("specify", "plan", "tasks", "implement", "converge")]
    assert run(root, "git", "branch", "--show-current") == "001-unread"
    assert len(run(root, "git", "branch").splitlines()) == 2
    assert list((root / "specs").iterdir()) == [root / "specs/001-unread"]


if __name__ == "__main__":
    for retry in (False, True):
        with tempfile.TemporaryDirectory() as folder:
            walk(Path(folder), retry)
    print("Direct and recovered feature walks passed with simulated Copilot")
