"""Check the scorer with deliberately wrong selections and incomplete observations."""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def exercise(root):
    folder = root / "evaluation"
    folder.mkdir(parents=True)
    script = folder / "check.py"
    script.write_bytes((ROOT / "evaluation/check.py").read_bytes())
    skill = Path(".github/skills/sdlc-handoff/SKILL.md")
    (root / skill).parent.mkdir(parents=True)
    (root / skill).write_bytes((ROOT / skill).read_bytes())
    data = json.loads((ROOT / "evaluation/observations.json").read_text())

    def run(code, raw=None):
        (folder / "observations.json").write_text(raw or json.dumps(data))
        result = subprocess.run([sys.executable, script], capture_output=True, text=True)
        if result.returncode != code:
            raise ValueError(result)
        return json.loads(result.stdout) if code != 2 else None

    run(0)
    run(2, json.dumps(data).replace('"used": false', '"used": true, "used": false', 1))
    data.append(json.loads(json.dumps(data[0])))
    data[-1]["notes"].update(used=True, baseline=False)
    data[-1]["release"].update(used=False, guided=False)
    if run(1) != dict(pairs=2, missed=1, incorrect=1, baseline_errors=1, guided_errors=1):
        raise ValueError("Incorrect paired scores")
    data[-1]["mismatch"]["used"] = "false"
    run(2)
    del data[-1]["notes"]
    run(2)
    data.pop()
    (root / skill).write_text((root / skill).read_text().replace('"pending"', '"approved"'))
    run(2)
    print("PASS recorded trials, missed and incorrect selections, malformed data and unsafe example")
