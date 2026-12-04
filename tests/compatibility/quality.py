"""Exercise both committed-file checks and their failure classifications."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from baseline import run

CHECK = Path(__file__).resolve().parents[2] / "quality/check.py"


def exercise(tmp):
    root = tmp / "quality-fixture"
    root.mkdir()

    def git(*args):
        return run(root, "git", *args)

    git("init", "-qb", "main")
    git("config", "user.name", "Fixture")
    git("config", "user.email", "fixture@example.invalid")
    git("config", "commit.gpgsign", "false")
    approvals = tmp / "approvals.json"

    def check(rule, status, code, missing=False, exceptions=None):
        args = [sys.executable, "-I", "-S", "-B", CHECK, "--rule", rule]
        if exceptions is not None:
            approvals.write_text(json.dumps(exceptions))
            args.extend(["--exceptions", approvals])
        env = dict(os.environ)
        if missing:
            env["PATH"] = str(tmp / "missing-tools")
        result = subprocess.run(args, cwd=root, text=True, capture_output=True, env=env)
        report, = json.loads(result.stdout)["results"]
        if result.returncode != code or report["rule"] != rule or report["status"] != status:
            raise ValueError((status, result))
        return report

    cases = [
        ("python-syntax", "sample.py", "raise RuntimeError('never execute')", "def broken(:"),
        ("json-records", "sample.json", '{"a": 1}', '{"a": 1, "a": 2}'),
    ]
    for rule, name, good, bad in cases:
        path = root / name
        path.write_text(good)
        git("add", name)
        git("commit", "-qm", "Valid input")
        if rule == "python-syntax":
            check("json-records", "unavailable", 2)
        path.write_text(bad)
        check(rule, "passed", 0)
        check(rule, "unavailable", 2, missing=True)
        git("add", name)
        git("commit", "-qm", "Violation")
        failure = check(rule, "failed", 1)
        if failure["violations"][0]["path"] != name:
            raise ValueError(failure)
        approval = dict(rule=rule, path=name, commit=git("rev-parse", "HEAD"),
                        approver="Fixture maintainer", reason="Temporary fixture",
                        reference="TEST-17", expires="9999-12-31", decision="approved")
        waived = check(rule, "excepted", 0, exceptions=[approval])
        if waived["exceptions"][0]["approval"] != approval:
            raise ValueError(waived)
        check(rule, "unavailable", 2, exceptions=[approval, approval])
        check(rule, "failed", 1, exceptions=[dict(approval, path="other")])
        check(rule, "unavailable", 2, exceptions=[dict(approval, expires="2000-01-01")])
        check(rule, "unavailable", 2, exceptions=[dict(approval, commit="0" * 40)])
        check(rule, "unavailable", 2, exceptions=[dict(approval, decision="pending")])
        check(rule, "unavailable", 2, missing=True, exceptions=[approval])
    for invalid in (b'{"nested":{"a":1,"a":2}}', b'{"value":NaN}', b'\xff'):
        (root / "sample.json").write_bytes(invalid)
        git("commit", "-qam", "Invalid JSON")
        check("json-records", "failed", 1)
    print("PASS rule fixtures, unavailable Git, scoped exceptions and stale approvals")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        exercise(Path(folder))
