"""Check a reviewer-supplied report against an existing feature. Never write files."""
import json
from pathlib import Path
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_fields(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate report field")
    return result


def populated(value):
    return isinstance(value, str) and value.strip()


def assess(feature, report):
    fields = {"sources", "findings", "checks", "uncertainty"}
    require(isinstance(report, dict) and report.keys() == fields, "Unexpected report fields")
    require(all(isinstance(v, list) for v in report.values()), "Expected arrays")
    require(len(report["sources"]) == 3, "Expected three feature excerpts")
    for name, quote in zip(("spec.md", "plan.md", "tasks.md"), report["sources"]):
        lines = (feature / name).read_text(encoding="utf-8").splitlines()
        require(populated(quote) and quote in lines, f"Missing excerpt in {name}")
    for item in report["findings"]:
        require(isinstance(item, dict) and item.keys() == {"severity", "evidence", "impact"}
                and item["severity"] in ("high", "medium", "low")
                and all(map(populated, item.values())), "Invalid finding")
    require(report["checks"], "List checks, including those not run")
    for check in report["checks"]:
        require(isinstance(check, dict) and check.keys() == {"name", "status", "detail"}
                and check["status"] in ("passed", "failed", "not_run")
                and all(map(populated, check.values())), "Invalid check")
    require(all(map(populated, report["uncertainty"])), "Explain each uncertainty")
    if report["findings"] or any(c["status"] == "failed" for c in report["checks"]):
        return "changes_requested"
    if report["uncertainty"] or any(c["status"] == "not_run" for c in report["checks"]):
        return "incomplete"
    return "no_reported_gaps"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python skills/report.py FEATURE_DIRECTORY < report.json")
    try:
        result = assess(Path(sys.argv[1]), json.load(sys.stdin, object_pairs_hook=unique_fields))
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        sys.exit(2)
    print(result)
    sys.exit(0 if result == "no_reported_gaps" else 1)
