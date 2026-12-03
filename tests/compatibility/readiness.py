"""Exercise required and optional decision checks with synthetic input."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def cases(root, script):
    path = root / "decisions/unread.json"
    path.parent.mkdir()

    def check(status):
        before = path.read_bytes() if path.exists() else None
        result = subprocess.run([sys.executable, script, "unread"], cwd=root,
                                capture_output=True, text=True)
        data = json.loads(result.stdout)
        if result.returncode != int(status != "ready") or data["status"] != status:
            raise ValueError((status, result))
        if (path.read_bytes() if path.exists() else None) != before:
            raise ValueError("Decision record changed")
        return data

    check("pending")
    question = dict(criterion="AC-2", question="Empty result?", owner="Product",
                    alternatives=["Message", "Blank list"], required=True)
    other = dict(question, question="Message tone?", required=False,
                 alternatives=["Friendly", "Neutral"])
    review = dict(version=1, feature="unread", questions={"empty": question, "tone": other},
                  decisions={})
    path.write_text(json.dumps(review))
    first = check("pending")
    os.utime(path, (1, 1))
    if check("pending") != first or first["pending"] != [{"id": "empty", **question}]:
        raise ValueError("Aged requirement changed or owner missing")
    path.write_text(json.dumps(dict(review, decisions={"empty": None})))
    check("pending")
    path.write_text(json.dumps(dict(review, questions={})))
    check("ready")
    review["decisions"]["empty"] = "Message"
    path.write_text(json.dumps(review))
    if check("ready")["advisory"] != [{"id": "tone", **other}]:
        raise ValueError("Optional question lost")
    for bad in (dict(review, feature="another"), dict(review, decisions={"empty": "unknown"}),
                dict(review, decisions={"orphan": "Message"}), dict(review, version=True),
                dict(review, questions={"empty": dict(question, owner=" ")}),
                dict(review, questions={"empty": dict(question, required="false")})):
        path.write_text(json.dumps(bad))
        check("invalid")
    path.write_text('{"questions": {},' + json.dumps(review)[1:])
    check("invalid")
    print("PASS required, advisory, aged and invalid decisions")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        cases(Path(tmp), Path(__file__).resolve().parents[2] / "extension/scripts/readiness.py")
