"""Read-only round trips for three fictional provider exports."""
import argparse
import json
from pathlib import Path
import re
import sys

from references import read, validate


# Provider fields map to a common reference plus provider-owned details.
MAPS = {
    "jira": ("work", {"key": "source_id", "summary": "title",
                      "assignee": "owner", "status": "state"}),
    "confluence": ("document", {"pageId": "source_id", "title": "title",
                                "maintainer": "owner", "version": "revision", "content": "body"}),
    "tests": ("test-run", {"runId": "source_id", "name": "title", "tester": "owner",
                           "artifact": "digest", "results": "results"}),
}


def normalize(provider, source, *, baseline=False):
    kind, fields = MAPS[provider]
    if not isinstance(source, dict) or source.keys() != fields.keys():
        raise ValueError("missing or unexpected source fields")
    data = {target: source[key] for key, target in fields.items()}
    for key, value in data.items():
        if key not in ("revision", "results") and (not isinstance(value, str) or not value.strip()):
            raise ValueError(f"invalid {key}")
    identity = data["source_id"]
    pattern = {"jira": "[A-Z]+-[1-9][0-9]*", "confluence": "[1-9][0-9]*",
               "tests": "[a-z][a-z0-9.-]*"}[provider]
    if not re.fullmatch(pattern, identity):
        raise ValueError("invalid provider ID")
    if provider == "confluence" and (type(data["revision"]) is not int or data["revision"] < 1):
        raise ValueError("invalid revision")
    if provider == "tests":
        results = data["results"]
        if (not re.fullmatch("sha256:[0-9a-f]{64}", data["digest"])
                or not isinstance(results, dict) or (baseline and not results)
                or any(not k.strip() or v not in ("pass", "fail") for k, v in results.items())):
            raise ValueError("invalid test evidence")
    ref = {"kind": kind, "id": provider + "." + identity.lower(),
           "title": data.pop("title"), "owner": data.pop("owner")}
    validate(ref)
    return {"reference": ref, "details": data}


def round_trip(provider, original, current, proposed):
    base = normalize(provider, original, baseline=True)
    live = normalize(provider, current)
    local = normalize(provider, proposed)
    if provider == "tests":
        expected = set(original["results"])
        if any(expected - set(item["results"]) for item in (current, proposed)):
            return {"status": "missing_result"}
    if live != base or local != base:
        return {"status": "conflict", "source_changed": live != base, "copy_changed": local != base}
    merged = {**local["reference"], **local["details"]}
    restored = {key: merged[target] for key, target in MAPS[provider][1].items()}
    return {"status": "unchanged", **local, "restored": restored}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider", choices=MAPS)
    parser.add_argument("original", type=Path)
    parser.add_argument("--current", type=Path, required=True)
    parser.add_argument("--copy", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = round_trip(args.provider, read(args.original), read(args.current), read(args.copy))
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        sys.exit(2)
    print(json.dumps(report))
    sys.exit(int(report["status"] != "unchanged"))
