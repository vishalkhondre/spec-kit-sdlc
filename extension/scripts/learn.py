"""Record a single production observation beside a project-owned brief."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from acceptance import fields, label, read
from verify import DIGEST

KEYS = "version feature observation deployment target digest owner measure smoke health observed verdict follow_up"


def identifier(value):
    return label(value) and len(value) <= 64 and re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", value)


def validate(record, brief):
    if (not fields(record, KEYS) or type(record["version"]) is not int or record["version"] != 1
            or not identifier(record["feature"]) or not identifier(record["observation"])
            or not all(label(record[k]) for k in ("deployment", "target", "digest", "owner", "measure"))
            or not DIGEST.fullmatch(record["digest"])):
        raise ValueError("Invalid observation identity, owner or measure")
    sections = re.findall(r"^## Measure[ \t]*\n(.*?)(?=^# |^## |\Z)", brief, re.M | re.S)
    if len(sections) != 1 or sections[0].strip() != record["measure"]:
        raise ValueError("Expected the exact measure from one brief Measure section")
    incomplete = False
    regression = False
    for group, states in (("smoke", ("pass", "fail")), ("health", ("healthy", "degraded"))):
        checks = record[group]
        if not isinstance(checks, list):
            raise ValueError(f"Expected a list for {group}")
        incomplete |= not checks
        for check in checks:
            if (not fields(check, "name status evidence") or not label(check["name"])
                    or check["status"] not in states or not label(check["evidence"])):
                raise ValueError(f"Invalid {group} check")
            regression |= check["status"] == states[1]
    if record["verdict"] not in ("met", "missed", "unknown"):
        raise ValueError("Invalid comparison verdict")
    if record["observed"] is None:
        if record["verdict"] != "unknown":
            raise ValueError("Missing observation requires an unknown verdict")
    elif not label(record["observed"]):
        raise ValueError("Supply a result or null")
    regression |= record["verdict"] == "missed"
    follow = record["follow_up"]
    if follow is not None and (not fields(follow, "reference action owner")
                               or not all(map(label, follow.values()))):
        raise ValueError("Invalid follow-up")
    if regression and follow is None:
        raise ValueError("A regression requires a follow-up reference, action and owner")
    if regression:
        return "follow_up_required"
    if incomplete or record["verdict"] == "unknown":
        return "incomplete"
    return "met"


def record_outcome(path):
    record = read(path)
    if not isinstance(record, dict) or not identifier(record.get("feature")):
        raise ValueError("Invalid brief ID")
    folder = Path("briefs")
    source = folder / (record["feature"] + ".md")
    if folder.is_symlink() or source.is_symlink():
        raise ValueError("Expected a project-local brief")
    raw = source.read_bytes()
    status = validate(record, raw.decode("utf-8").replace("\r\n", "\n"))
    directory = folder / "outcomes" / record["feature"]
    if directory.parent.is_symlink() or directory.is_symlink():
        raise ValueError("Expected a project-local outcome directory")
    directory.mkdir(parents=True, exist_ok=True)
    destination = directory / (record["observation"] + ".json")
    report = {"brief": str(source), "brief_sha256": hashlib.sha256(raw).hexdigest(),
              "status": status, "record": record}
    with destination.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    return {"status": status, "path": str(destination)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, required=True)
    try:
        print(json.dumps(record_outcome(parser.parse_args().record)))
    except (ValueError, OSError, RecursionError) as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}))
        raise SystemExit(1)
