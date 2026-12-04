"""Validate the handoff fixture and score manually observed Claude Code trials."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".github/skills/sdlc-handoff/SKILL.md"
CASES = {"notes": False, "release": True, "mismatch": True}


def unique(items):
    record = dict(items)
    if len(record) != len(items):
        raise ValueError("Ambiguous duplicate field")
    return record


def structure(text):
    header, separator, body = text.partition("\n---\n")
    lines = header.splitlines()
    if (not separator or len(lines) != 3 or lines[:2] != ["---", "name: sdlc-handoff"]
            or not lines[2].startswith("description: ") or not lines[2][13:].strip()):
        raise ValueError("Unexpected handoff front matter")
    sample = body.partition("```json\n")[2].partition("\n```")
    if not sample[1]:
        raise ValueError("Missing example")
    example = json.loads(sample[0], object_pairs_hook=unique)
    if (not isinstance(example, dict) or example.get("kind") != "simulation"
            or example.get("human_decision") != "pending"):
        raise ValueError("Expected an advisory example")


def score(trials):
    if not isinstance(trials, list) or not trials:
        raise ValueError("Supply paired trials")
    totals = dict(pairs=len(trials), missed=0, incorrect=0, baseline_errors=0, guided_errors=0)
    for trial in trials:
        if not isinstance(trial, dict) or trial.keys() != CASES.keys():
            raise ValueError("Each pair needs all three cases")
        for name, expected in CASES.items():
            row = trial[name]
            if (not isinstance(row, dict) or row.keys() != {"used", "baseline", "guided", "evidence"}
                    or any(type(row[k]) is not bool for k in ("used", "baseline", "guided"))
                    or not isinstance(row["evidence"], str) or not row["evidence"].strip()):
                raise ValueError(f"Invalid observation for {name}")
            totals["missed"] += expected and not row["used"]
            totals["incorrect"] += not expected and row["used"]
            for mode in ("baseline", "guided"):
                totals[mode + "_errors"] += not row[mode]
    return totals


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).with_name("observations.json")
    if len(sys.argv) > 2:
        sys.exit("Usage: python evaluation/check.py [observations.json]")
    try:
        structure(SKILL.read_text(encoding="utf-8"))
        totals = score(json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique))
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        sys.exit(2)
    print(json.dumps(totals))
    sys.exit(int(any(v for k, v in totals.items() if k != "pairs")))
