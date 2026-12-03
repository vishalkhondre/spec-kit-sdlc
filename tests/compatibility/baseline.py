"""Create two independent reading-list projects and compare their durable state."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

# Release tag -> (peeled commit, bundled Git extension)
RELEASES = {
    "1.4.6": ("0595db95189247d4b8fc913c3a9acb2346d15fd1", "1.0.9"),
    "1.4.7": ("d368e78c2a790f0312b09ec599edde34404a1b1d", "1.0.10"),
}
FEATURE = "001-unread"
FILES = {
    ".specify/memory/constitution.md": "# Reading list\n\nKeep reader data local. Test filters before release.\n",
    "reading.py": "def unread(books):\n    return [book for book in books if not book['read']]\n",
    "specs/001-unread/spec.md": "# Unread books\n\nShow unread titles in their original order.\n",
    "specs/001-unread/plan.md": "# Plan\n\nFilter locally, then add a display control.\n",
    "specs/001-unread/tasks.md": "- [x] T001 Implement unread filter\n- [ ] T002 Add display control\n",
}
EDIT = "specs/001-unread/spec.md"


def run(root, *args):
    result = subprocess.run(args, cwd=root, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f"{args} failed: {result.stderr} {result.stdout}")
    return result.stdout.strip()


def snapshot(root):
    return {
        "files": {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
                  for name in FILES},
        "branches": run(root, "git", "branch", "--format=%(refname:short)").splitlines(),
        "active": run(root, "git", "branch", "--show-current"),
        "edited": run(root, "git", "diff", "--name-only").splitlines(),
    }


def create(root, cli, version):
    root = root.resolve()
    if root.exists():
        raise FileExistsError(root)
    run(root.parent, cli, "init", root.name, "--integration", "copilot", "--extension",
        "git", "--script", "sh", "--ignore-agent-tools", "--non-interactive")
    manifest = json.loads((root / ".specify/integrations/copilot.manifest.json").read_text())
    registry = json.loads((root / ".specify/extensions/.registry").read_text())
    git_ext = registry["extensions"]["git"]
    if (manifest["integration"], manifest["version"], git_ext["version"], git_ext["enabled"]) != (
            "copilot", version, RELEASES[version][1], True):
        raise ValueError("Unexpected integration or Git extension")
    for command in ("specify", "plan", "tasks", "implement", "converge", "git-feature"):
        if not (root / f".github/skills/speckit-{command}/SKILL.md").is_file():
            raise ValueError(f"Missing native skill: {command}")

    def git(*args):
        return run(root, "git", *args)

    git("init", "-q", "-b", "main")
    git("config", "user.name", "Fixture")
    git("config", "user.email", "fixture@example.invalid")
    git("config", "commit.gpgsign", "false")
    git("add", ".")
    git("commit", "-qm", "Initialise reading list")
    for script in ("extensions/git/scripts/bash/create-new-feature-branch.sh",
                   "scripts/bash/create-new-feature.sh"):
        run(root, "bash", ".specify/" + script, "--number", "1", "--short-name",
            "unread", "Filter unread books")
    if not (root / EDIT).is_file():
        raise ValueError("Native feature creation did not produce the expected spec")
    for name, content in FILES.items():
        (root / name).write_bytes(content.encode())
    git("add", ".")
    git("commit", "-qm", "Implement the filter and leave the UI pending")
    with (root / EDIT).open("ab") as stream:
        stream.write(b"Local edit: preserve the empty-list message.\n")
    run(root, sys.executable, "-B", "-c",
        "from reading import unread; a,b,c = [{'read': x, 'id': i} for i,x in enumerate((False,True,False))]; "
        "raise SystemExit(unread([a,b,c]) != [a,c] or unread([]) != [])")
    state = snapshot(root)
    if (sorted(state["branches"]), state["active"], state["edited"]) != (
            [FEATURE, "main"], FEATURE, [EDIT]):
        raise ValueError(state)
    return state


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=RELEASES)
    parser.add_argument("--cli", default="specify", help="Executable on PATH or absolute path")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        first, second = [create(Path(tmp) / name, args.cli, args.version)
                         for name in ("first", "second")]
        if first != second:
            raise SystemExit("Different project files or Git state across runs")
        if first != json.loads(Path(__file__).with_name("expected.json").read_text()):
            raise SystemExit("Project differs from the recorded baseline")
        print(json.dumps(first, indent=2, sort_keys=True))
