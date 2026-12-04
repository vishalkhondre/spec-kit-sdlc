"""Verify round trips and refusal to overwrite conflicting provider exports."""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def exercise(root):
    root.mkdir()
    paths = [root / name for name in ("original", "current", "copy")]

    def run(status, live, local):
        for path, data in zip(paths, (source, live, local)):
            path.write_text(json.dumps(data))
        before = {p: p.read_bytes() for p in root.iterdir()}
        result = subprocess.run([sys.executable, ROOT / "adapters/mappings.py", provider,
                                 paths[0], "--current", paths[1], "--copy", paths[2]],
                                cwd=root, text=True, capture_output=True)
        assert before == {p: p.read_bytes() for p in root.iterdir()}
        if status is None:
            assert result.returncode == 2 and not result.stdout, result
            return
        report = json.loads(result.stdout)
        assert result.returncode == int(status != "unchanged") and report["status"] == status
        if status == "unchanged":
            assert report["restored"] == source and report["reference"]["id"] == expected
        else:
            assert "restored" not in report

    for provider, expected in [("jira", "jira.read-42"), ("confluence", "confluence.302"),
                               ("tests", "tests.qa-18")]:
        source = json.loads((ROOT / f"docs/examples/mappings/{provider}.json").read_text())
        run("unchanged", source, source)
        run(None, source, dict(source, extra=True))
        if provider == "jira":
            run("conflict", source, dict(source, status="Done"))
        elif provider == "confluence":
            changed = dict(source, version=5, content="Show the newest title first.")
            run("conflict", changed, source)
            run("conflict", changed, dict(source, title="Local edit"))
            run("conflict", dict(source, content="Silent edit"), source)
            run(None, dict(source, version=True), source)
        else:
            missing = dict(source, results={"TC-01": "pass"})
            run("missing_result", missing, source)
            run("missing_result", dict(source, results={}), source)
            run("missing_result", source, missing)
            run("conflict", dict(source, artifact="sha256:" + "a" * 64), source)
            run(None, source, dict(source, results={"TC-02": None}))
    print("PASS provider round trips, changed revisions, missing results and input preservation")
