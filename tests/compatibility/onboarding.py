"""Exercise the onboarding workflow in a disposable existing application."""
import argparse
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile

from baseline import run

HERE = Path(__file__).resolve().parents[2] / "onboarding"


def exercise(root, cli=None):
    if cli:
        run(root.parent, cli, "init", root.name, "--integration", "copilot", "--script", "sh",
            "--ignore-agent-tools", "--non-interactive")
    else:
        root.mkdir()
    guide_text = (HERE.parent / "docs/onboarding.md").read_text(encoding="utf-8")
    app = root / "reading.py"
    app.write_text(re.search(r"```python\n(.*?)```", guide_text, re.S).group(1))
    guide = root / "README.md"
    guide.write_text("# Reading list\nRun python -m unittest\n")
    data = json.loads(re.search(r"```json\n(.*?)```", guide_text, re.S).group(1))
    test_entry = data["tests"][0]
    source = root / "onboarding.json"
    source.write_text(json.dumps(data))
    original = {f: f.read_bytes() for f in (app, guide, source)}
    helper = [sys.executable, HERE / "inventory.py"]
    command = [cli, "workflow", "run", HERE / "workflow.yml", "--json"] if cli else helper
    output = root / "APPLICATION.md"
    for attempt in range(2):
        result = run(root, *command)
        if cli and json.loads(result)["status"] != "completed":
            raise ValueError(result)
        if any(f.read_bytes() != content for f, content in original.items()):
            raise ValueError("Existing application changed")
        if not attempt:
            draft = output.read_text()
            for expected in ("reading.py#L1", "reading.py#L2", "README.md#L2",
                             "python -m unittest", "Review required", "Order matters"):
                if expected not in draft:
                    raise ValueError(expected)
            edited = draft + "\nMaintainer note\n"
            output.write_text(edited)
        elif output.read_text() != edited:
            raise ValueError("Lost maintainer edit")
    if run(root, *helper, "--preview") != draft.strip():
        raise ValueError("Preview differs")
    (root.parent / "outside").write_text("Run python -m unittest")
    (root / "linked").symlink_to(root.parent / "outside")
    for change in ({"anchor": "missing"}, {"anchor": "i"}, {"file": "../outside"},
                   {"file": "linked"},
                   {"text": "another command"}):
        data["tests"] = [dict(test_entry, **change)]
        source.write_text(json.dumps(data))
        result = subprocess.run(helper, cwd=root, capture_output=True)
        if result.returncode != 2 or output.read_text() != edited:
            raise ValueError(change)
    source.write_bytes(original[source])
    output.rename(root / "saved.md")
    output.symlink_to(guide)
    result = subprocess.run(helper, cwd=root, capture_output=True)
    if result.returncode != 2 or guide.read_bytes() != original[guide]:
        raise ValueError("Linked destination accepted")
    print("PASS onboarding, rerun, preview and invalid references", cli or "offline")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli")
    with tempfile.TemporaryDirectory() as folder:
        exercise(Path(folder) / "books", parser.parse_args().cli)
