"""Verify create-only production observations and explicit evidence gaps."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

EXAMPLES = Path(__file__).resolve().parents[2] / "docs/examples/outcomes"


def cases(root, script):
    helper = (root / script).resolve()
    project = root / "outcome-project"
    project.mkdir()
    (project / ".specify").mkdir()
    subprocess.run([sys.executable, helper.with_name("brief.py"), "unread",
                    "--owner", "Reading team", "--problem", "Long list", "--outcome", "Find books",
                    "--scope", "Local", "--measure", "Every unread title appears once and no finished titles appear"],
                   cwd=project, check=True, capture_output=True)
    brief = project / "briefs/unread.md"
    original = brief.read_bytes()
    initial = json.loads((EXAMPLES / "initial.json").read_text())
    regression = json.loads((EXAMPLES / "regression.json").read_text())
    history = project / "briefs/outcomes/unread"
    source = project / "observation.json"

    def case(record, status):
        source.write_text(json.dumps(record))
        before = {p: p.read_bytes() for p in history.glob("*.json")}
        result = subprocess.run([sys.executable, helper, "--record", source],
                                cwd=project, capture_output=True, text=True)
        response = json.loads(result.stdout)
        if result.returncode != int(status == "blocked") or response["status"] != status:
            raise ValueError((record, result))
        if brief.read_bytes() != original or any(p.read_bytes() != v for p, v in before.items()):
            raise ValueError("Project work changed")
        if status == "blocked":
            if set(history.glob("*.json")) != set(before):
                raise ValueError("Unexpected history entry")
        else:
            saved = json.loads((project / response["path"]).read_text())
            if (saved["record"] != record or saved["status"] != status
                    or saved["brief_sha256"] != hashlib.sha256(original).hexdigest()):
                raise ValueError(saved)

    case(initial, "met")
    (history / "initial.json").write_text("Local edit")
    case(initial, "blocked")
    case(regression, "follow_up_required")
    case(dict(initial, observation="unknown", observed=None, verdict="unknown"), "incomplete")
    case(dict(initial, observation="no-smoke", smoke=[]), "incomplete")
    case(dict(initial, observation="unknown-regression", observed=None, verdict="unknown",
              smoke=[], health=regression["health"], follow_up=regression["follow_up"]),
         "follow_up_required")
    case(dict(initial, observation="no-health", health=[]), "incomplete")
    case(dict(initial, observation="bad-smoke", smoke=regression["smoke"],
              follow_up=regression["follow_up"]), "follow_up_required")
    for change in ({"measure": "another goal"}, {"observed": None}, {"owner": ""},
                   {"digest": "latest"}, {"health": regression["health"]},
                   {"smoke": [{"status": "pass"}]}, {"version": True}):
        case(dict(initial, observation="invalid", **change), "blocked")
    case(dict(regression, observation="no-action", follow_up=None), "blocked")
    case(dict(initial, observation="../escape"), "blocked")
    case(dict(initial, feature="absent"), "blocked")
    case(dict(regression, observation="no-owner",
              follow_up=dict(regression["follow_up"], owner="")), "blocked")
    brief.write_bytes(original + b"\n## Measure\n\nAnother goal\n")
    original = brief.read_bytes()
    case(dict(initial, observation="ambiguous"), "blocked")
    print("PASS success, regression, incomplete observations and history preservation")
