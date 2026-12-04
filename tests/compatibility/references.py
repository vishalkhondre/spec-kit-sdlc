"""Replay the documented adapter fixtures with a disposable ledger."""
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "docs/examples/references"


def exercise(root):
    root.mkdir()
    ledger = root / "links.db"
    source = root / "ref.json"
    snapshot = root / "issues.json"
    record = json.loads((DATA / "unread.json").read_text())
    inventory = json.loads((DATA / "issues.json").read_text())
    source.write_text(json.dumps(record))
    remote = ["--github-snapshot", snapshot]
    save = ["--reserve", ledger]

    def run(status, *options):
        result = subprocess.run([sys.executable, ROOT / "adapters/references.py", source, *options],
                                cwd=root, text=True, capture_output=True)
        if status is None:
            if result.returncode != 2 or result.stdout:
                raise ValueError(result)
            return
        if result.returncode or json.loads(result.stdout)["status"] != status:
            raise ValueError(result)
        return json.loads(result.stdout)

    run(None, *remote, *save)
    run(None, "--reserve", ":memory:")
    with sqlite3.connect(root / "existing.db") as other:
        other.execute("CREATE TABLE project (id TEXT)")
    other.close()
    run(None, "--reserve", root / "existing.db")
    snapshot.write_text('{"repository":"example/reading-list","issues":[],"issues":[]}')
    run(None, *remote, *save)
    snapshot.write_text(json.dumps(inventory))
    proposal = run("preview", *remote)["github"]["proposal"]
    assert proposal == {"title": record["title"], "body": "<!-- sdlc:reading-list.unread -->"}
    assert not ledger.exists()
    run("reserved", *remote, *save)
    run("unchanged", *remote, *save)
    source.write_text(json.dumps(dict(record, owner="Other team")))
    run(None, *remote, *save)
    source.write_text(json.dumps(record))
    inventory["issues"][0]["body"] = proposal["body"]
    snapshot.write_text(json.dumps(inventory))
    assert run("preview", *remote)["github"]["number"] == 17
    run(None, *remote, *save)
    inventory["issues"].append(dict(inventory["issues"][0], number=18, state="open"))
    snapshot.write_text(json.dumps(inventory))
    run(None, *remote, *save)
    snapshot.unlink()
    run(None, *remote, *save)
    with sqlite3.connect(ledger) as db:
        rows = db.execute("SELECT value FROM sdlc_refs").fetchall()
        assert len(rows) == 1 and json.loads(rows[0][0])["reference"] == record
    db.close()
    for kind in ("work", "document", "test-run"):
        source.write_text(json.dumps(dict(record, id="local." + kind, kind=kind)))
        run("reserved", *save)
        run("unchanged", *save)
    source.write_text(json.dumps(dict(record, id="")))
    run(None, *save)
    print("PASS local and GitHub replay, closed matches, ambiguity, conflicts and missing inventory")
