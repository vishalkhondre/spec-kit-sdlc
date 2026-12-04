"""Report Python and JSON quality rules on committed Git blobs without running project code."""
import argparse
from datetime import datetime, timezone, date
import json
from pathlib import Path
import subprocess

RULES = {"python-syntax": ".py", "json-records": ".json"}


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON key")
    return result


def reject_constant(value):
    raise ValueError("nonstandard JSON number: " + value)


def parse(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject_constant)


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, check=True, timeout=30).stdout


def approvals(path, revision):
    if path is None:
        return {}
    entries = parse(path.read_bytes())
    if not isinstance(entries, list):
        raise ValueError("expected an array of approvals")
    result = {}
    for item in entries:
        if (not isinstance(item, dict) or set(item) != {
                "rule", "path", "commit", "approver", "reason", "reference", "expires", "decision"}
                or not all(isinstance(v, str) and v.strip() == v and v for v in item.values())
                or item["rule"] not in RULES or item["decision"] != "approved"
                or item["commit"] != revision
                or date.fromisoformat(item["expires"]) < datetime.now(timezone.utc).date()):
            raise ValueError("invalid, stale or expired approval")
        key = item["rule"], item["path"]
        if key in result:
            raise ValueError("duplicate approval")
        result[key] = item
    return result


def inspect(rule, filename, data):
    if rule == "python-syntax":
        compile(data, filename, "exec", dont_inherit=True)
    else:
        parse(data)


def evaluate(rule, files, exceptions):
    report = {"rule": rule, "checked": 0, "violations": [], "exceptions": [], "unavailable": []}
    for mode, oid, filename in files:
        if not filename.endswith(RULES[rule]):
            continue
        if mode not in ("100644", "100755"):
            report["unavailable"].append({"path": filename, "reason": "not a regular file"})
            continue
        try:
            data = git("cat-file", "blob", oid)
            inspect(rule, filename, data)
        except (SyntaxError, ValueError) as error:
            finding = {"path": filename, "reason": str(error)}
            approval = exceptions.get((rule, filename))
            if approval:
                report["exceptions"].append({**finding, "approval": approval})
            else:
                report["violations"].append(finding)
        except (OSError, subprocess.SubprocessError, RecursionError, OverflowError) as error:
            report["unavailable"].append({"path": filename, "reason": str(error)})
            continue
        report["checked"] += 1
    if not report["checked"] and not report["unavailable"]:
        report["unavailable"].append({"reason": "no matching files"})
    if report["unavailable"]:
        report["status"] = "unavailable"
    elif report["violations"]:
        report["status"] = "failed"
    elif report["exceptions"]:
        report["status"] = "excepted"
    else:
        report["status"] = "passed"
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", choices=RULES)
    parser.add_argument("--exceptions", type=Path, help="Independent, reviewed approval records")
    args = parser.parse_args()
    rules = [args.rule] if args.rule else list(RULES)
    try:
        revision = git("rev-parse", "--verify", "HEAD^{commit}").decode().strip()
        approved = approvals(args.exceptions, revision)
        files = []
        for entry in git("ls-tree", "-rz", "--full-tree", revision).split(b"\0"):
            if entry:
                metadata, path = entry.split(b"\t", 1)
                mode, _, oid = metadata.decode().split()
                files.append((mode, oid, path.decode()))
        reports = [evaluate(rule, files, approved) for rule in rules]
    except (OSError, ValueError, subprocess.SubprocessError, RecursionError) as error:
        print(json.dumps({"results": [{"rule": rule, "status": "unavailable", "reason": str(error)}
                                      for rule in rules]}))
        return 2
    print(json.dumps({"commit": revision, "results": reports}))
    if any(r["unavailable"] for r in reports):
        return 2
    return int(any(r["violations"] for r in reports))


if __name__ == "__main__":
    raise SystemExit(main())
