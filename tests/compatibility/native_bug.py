"""Exercise upstream bugfix dispatch and its review pause with a local Copilot stand-in."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from baseline import run


def exercise(tmp, cli):
    root = tmp / "sample"
    run(tmp, cli, "init", root.name, "--integration", "copilot", "--script", "sh",
        "--ignore-agent-tools", "--non-interactive")
    run(root, cli, "extension", "add", "bug", "--version", "1.0.2")
    run(root, cli, "workflow", "add", "bugfix", "--version", "1.0.1")
    stub = tmp / "copilot"
    stub.write_text('#!/bin/bash\nset -eu\necho "${2%% *}" >> calls\necho done\n')
    stub.chmod(0o755)

    def workflow(*args):
        result = subprocess.run([cli, "workflow", *args, "--json"], cwd=root,
                                env=dict(os.environ, PATH=f"{tmp}:{os.environ['PATH']}"),
                                stdin=subprocess.DEVNULL, text=True, capture_output=True)
        return json.loads(result.stdout)

    paused = workflow("run", "bugfix", "-i", "slug=filter", "-i", "integration=copilot",
                      "-i", "report=READ-43 finished item shown by test_filter.py")
    calls = root / "calls"
    if (paused["status"] != "paused" or paused["current_step_id"] != "review-assessment"
            or calls.read_text().splitlines() != ["/speckit-bug-assess"]):
        raise ValueError(paused)
    done = workflow("resume", paused["run_id"], "-i", "bug_review_assessment_verdict=approve")
    expected = ["/speckit-bug-assess", "/speckit-bug-fix", "/speckit-bug-test"]
    if done["status"] != "completed" or calls.read_text().splitlines() != expected:
        raise ValueError(done)
    print("PASS native assessment, review gate, fix and test dispatch with simulated Copilot")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", default="specify")
    with tempfile.TemporaryDirectory() as folder:
        exercise(Path(folder), parser.parse_args().cli)
