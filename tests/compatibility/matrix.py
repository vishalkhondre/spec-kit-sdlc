"""Run source checks or exercise pinned Spec Kit CLIs in disposable projects."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import acceptance
import brief
import changes
import engineering
import evaluation_cases
import onboarding
import provider_cases
import quality
import readiness
import references
import release
import learn
import trial_cases
import verify
from baseline import RELEASES

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parents[1] / "extension/scripts"


def offline(root):
    (root / ".specify").mkdir()
    acceptance.cases(root, SCRIPTS / "acceptance.py")
    release.cases(root, SCRIPTS / "release.py")
    learn.cases(root, SCRIPTS / "learn.py")
    changes.exercise(root)
    quality.exercise(root)
    engineering.exercise(root / "engineering")
    evaluation_cases.exercise(root / "trial")
    onboarding.exercise(root / "books")
    brief.cases(root, SCRIPTS / "brief.py")
    readiness.cases(root, SCRIPTS / "readiness.py")
    references.exercise(root / "references")
    trial_cases.exercise()
    provider_cases.exercise(root / "mappings")
    verify.cases(root, SCRIPTS / "verify.py")
    print("PASS offline brief, readiness and QA checks")


def matrix(root, versions):
    tools = {}
    for version in versions:
        commit, _ = RELEASES[version]
        env = root / version
        cli = env / "bin/specify"
        print(f"Testing Spec Kit {version} at {commit}", flush=True)
        subprocess.run(["uv", "venv", "--python", sys.executable, env], check=True)
        subprocess.run(["uv", "pip", "install", "--python", env / "bin/python",
                        f"git+https://github.com/github/spec-kit.git@{commit}"], check=True)
        tools[version] = cli
        for name in ("baseline", "brief", "preset", "verify"):
            subprocess.run([sys.executable, HERE / f"{name}.py", version, "--cli", cli],
                           check=True)
        subprocess.run([sys.executable, HERE / "onboarding.py", "--cli", cli], check=True)
        if version == "1.4.6":
            path = f"{cli.parent}{os.pathsep}{os.environ['PATH']}"
            for name in ("bundle", "workflow"):
                subprocess.run([sys.executable, HERE / f"{name}.py"],
                               env=dict(os.environ, PATH=path), check=True)
    if {"1.4.6", "1.4.7"} <= tools.keys():
        subprocess.run([sys.executable, HERE / "upgrade.py", tools["1.4.6"], tools["1.4.7"]],
                       check=True)
    print("PASS selected matrix:", ", ".join(versions))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selection", choices=["offline", "all", *RELEASES])
    args = parser.parse_args()
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        parser.error("Run with assertions enabled")
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        if args.selection == "offline":
            offline(root)
        else:
            matrix(root, list(RELEASES) if args.selection == "all" else [args.selection])
