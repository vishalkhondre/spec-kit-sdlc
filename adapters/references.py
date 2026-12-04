"""Preview or reserve one project reference locally. Never contact a provider."""
import argparse
import json
from pathlib import Path
import re
import sqlite3
import sys


def unique(pairs):
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError("duplicate field")
    return record


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def validate(record):
    if (not isinstance(record, dict) or record.keys() != {"id", "kind", "owner", "title"}
            or not all(isinstance(v, str) and v.strip() for v in record.values())
            or not re.fullmatch(r"[a-z][a-z0-9.-]{0,95}", record["id"])
            or record["kind"] not in ("work", "document", "test-run")):
        raise ValueError("invalid reference")


def github(record, snapshot):
    """Map a complete, normalized issue inventory to a link or proposed request."""
    if record["kind"] != "work" or not isinstance(snapshot, dict):
        raise ValueError("expected a work item and GitHub inventory")
    repo = snapshot.get("repository")
    issues = snapshot.get("issues")
    if (not isinstance(repo, str) or not re.fullmatch(r"[\w-]+/[\w.-]+", repo, re.ASCII)
            or repo.split("/")[1] in (".", "..") or not isinstance(issues, list)):
        raise ValueError("invalid inventory")
    marker = f'<!-- sdlc:{record["id"]} -->'
    matches = []
    numbers = set()
    for issue in issues:
        if (not isinstance(issue, dict) or type(issue.get("number")) is not int
                or issue["number"] < 1 or issue["number"] in numbers
                or issue.get("state") not in ("open", "closed")
                or not isinstance(issue.get("body"), str)):
            raise ValueError("invalid issue")
        numbers.add(issue["number"])
        if marker in issue["body"]:
            matches.append(issue["number"])
    if len(matches) > 1:
        raise ValueError("ambiguous issue links")
    if matches:
        return {"repository": repo, "number": matches[0]}
    return {"repository": repo, "proposal": {"title": record["title"], "body": marker}}


def reserve(path, item):
    key = item["reference"]["id"]
    value = json.dumps(item, sort_keys=True)
    if str(path) == ":memory:":
        raise ValueError("use a persistent ledger")
    db = sqlite3.connect(path)
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            tables = db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            if tables and tables != [("sdlc_refs",)]:
                raise ValueError("choose a dedicated ledger")
            db.execute("CREATE TABLE IF NOT EXISTS sdlc_refs (id TEXT PRIMARY KEY, value TEXT NOT NULL)")
            inserted = db.execute("INSERT INTO sdlc_refs VALUES (?, ?) ON CONFLICT(id) DO NOTHING",
                                  (key, value)).rowcount
            if inserted:
                return "reserved"
            previous = db.execute("SELECT value FROM sdlc_refs WHERE id = ?", (key,)).fetchone()
            if not previous or previous[0] != value:
                raise ValueError("reference conflict, review existing reservation")
            return "unchanged"
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("--github-snapshot", type=Path)
    parser.add_argument("--reserve", type=Path, help="dedicated project SQLite ledger")
    args = parser.parse_args()
    record = read(args.reference)
    validate(record)
    item = {"reference": record}
    if args.github_snapshot:
        try:
            inventory = read(args.github_snapshot)
        except OSError as error:
            raise ValueError("provider inventory unavailable, no reservation") from error
        item["github"] = github(record, inventory)
    status = reserve(args.reserve, item) if args.reserve else "preview"
    print(json.dumps({"status": status, **item}))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, sqlite3.Error) as error:
        print(error, file=sys.stderr)
        sys.exit(2)
