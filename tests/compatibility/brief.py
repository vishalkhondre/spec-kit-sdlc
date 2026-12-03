"""Exercise the installed brief command on a project with pending work."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

from baseline import RELEASES, create, run, snapshot

EXT = Path(__file__).resolve().parents[2] / "extension"


def cases(root, script):
    args = ["--owner", "Reading team", "--problem", "Long list", "--outcome",
            "Find unread titles", "--scope", "Local only", "--measure", "No finished titles"]
    command = [sys.executable, script]
    run(root, *command, "unread", *args)
    path = root / "briefs/unread.md"
    original = path.read_text()
    if not all(value in original for value in args[1::2]):
        raise ValueError("Brief missing a user value")
    for edit in ("", "\nLocal note\n"):
        path.write_text(original + edit)
        result = subprocess.run([*command, "unread", *args], cwd=root, capture_output=True)
        if result.returncode != 1 or path.read_text() != original + edit:
            raise ValueError("Existing brief overwritten or retry not reported")
    for slug, options in [("../elsewhere", args), ("blank", args[:-1] + [" "])]:
        if subprocess.run([*command, slug, *options], cwd=root, capture_output=True).returncode != 2:
            raise ValueError("Invalid brief accepted")
    if list(path.parent.iterdir()) != [path]:
        raise ValueError("Unexpected brief files")


def check(root, cli, version):
    before = create(root, cli, version)
    run(root, cli, "extension", "add", "--dev", str(EXT))
    installed = snapshot(root)
    allowed = {".specify/extensions.yml", ".specify/extensions/.registry"}
    before["edited"] = sorted(set(before["edited"]) | allowed)
    if installed != before:
        raise ValueError("Install changed files beyond the two extension registries")
    script = ".specify/extensions/sdlc/scripts/brief.py"
    skill = root / ".github/skills/speckit-sdlc-brief/SKILL.md"
    if script not in skill.read_text():
        raise ValueError("Copilot skill does not reference the installed helper")
    cases(root, script)
    if snapshot(root) != before:
        raise ValueError("Unexpected changes to briefs or existing work")
    print("PASS", version, "registration, content, retries, validation, branches and project files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=RELEASES)
    parser.add_argument("--cli", default="specify")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        check(Path(tmp) / "sample", args.cli, args.version)
