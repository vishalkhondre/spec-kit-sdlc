"""Exercise reviewer-authored reports with a real failing and passing filter."""
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def exercise(root):
    guide = (ROOT / "docs/engineering.md").read_text(encoding="utf-8")
    command = re.search(r"```bash\n(.*?)\n```", guide, re.S).group(1)
    assert subprocess.check_output(["bash", "-eu", "-c", command], cwd=ROOT,
                                   text=True).strip() == "no_reported_gaps"
    report = json.loads(command.split("<<'JSON'\n")[1].split("\nJSON")[0])
    finding = json.loads(re.search(r"```json\n(.*?)\n```", guide, re.S).group(1))
    feature = root / "specs/001-inbox"
    feature.mkdir(parents=True)
    for name, line in zip(("spec.md", "plan.md", "tasks.md"), report["sources"]):
        (feature / name).write_text(line + "\n", encoding="utf-8")

    def snapshot():
        return {p: p.read_bytes() for p in feature.rglob("*") if p.is_file()}

    def check(code, outcome, raw=None):
        before = snapshot()
        run = subprocess.run([sys.executable, ROOT / "skills/report.py", feature],
                             input=raw or json.dumps(report), text=True, capture_output=True)
        assert (run.returncode, run.stdout.strip()) == (code, outcome), run
        assert snapshot() == before

    for body, expected in [("return rows", 1), ("return [r for r in rows if not r[1]]", 0)]:
        program = root / "inbox.py"
        program.write_text(f"def unread(rows):\n    {body}\n"
                           "assert unread([(1, True), (2, False)]) == [(2, False)]\n")
        run = subprocess.run([sys.executable, program], capture_output=True)
        assert run.returncode == expected
        if expected:
            assert b"AssertionError" in run.stderr
            report["findings"] = [finding]
            check(1, "changes_requested")
            report["findings"] = []
            report["checks"].append(dict(name="filter", status="failed", detail="Both IDs"))
            check(1, "changes_requested")
            report["checks"].pop()
        else:
            check(0, "no_reported_gaps")
            check(2, "", '{"findings": [' + json.dumps(finding) + '], ' + json.dumps(report)[1:])
            report["findings"] = [dict(finding, severity="unknown")]
            check(2, "")
            report["findings"] = []
    report["uncertainty"] = ["Does sync preserve read state? Need sync logs."]
    check(1, "incomplete")
    report["uncertainty"] = []
    report["checks"] = [dict(name="sync", status="not_run", detail="No test account")]
    check(1, "incomplete")
    report["checks"][0]["detail"] = ""
    check(2, "")
    report["checks"][0]["detail"] = "Offline"
    report["sources"][0] = "Stale requirement"
    check(2, "")
    (feature / "spec.md").unlink()
    check(2, "")
    print("PASS engineering reports, mixed-list regression and feature preservation")
