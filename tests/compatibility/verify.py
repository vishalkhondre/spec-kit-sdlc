"""Test the installed evidence checker. No external approval service required."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import acceptance
import release
import learn
from baseline import RELEASES, create, run, snapshot

EXT = Path(__file__).resolve().parents[2] / "extension"
A = "sha256:" + "a" * 64
B = "sha256:" + "b" * 64
RECORD = dict(version=1, feature="unread", digest=A, test_run="verify-sample", decision="approved")


def cases(root, script):
    evidence = root / "qa.json"

    def case(reason, record=RECORD, digest=A):
        text = json.dumps(record) if isinstance(record, dict) else record
        if text is None:
            evidence.unlink(missing_ok=True)
        else:
            evidence.write_text(text)
        result = subprocess.run([sys.executable, script, "--feature", "unread", "--digest",
                                 digest, "--evidence", str(evidence)], cwd=root,
                                text=True, capture_output=True)
        passed = reason == "match"
        if result.returncode != int(not passed) or json.loads(result.stdout) != {
                "matched": passed, "reason": reason}:
            raise ValueError((reason, result))
        if text is not None and evidence.read_text() != text:
            raise ValueError("Evidence changed")

    case("match")
    case("digest_mismatch", digest=B)
    case("match", dict(RECORD, digest=B), B)
    case("qa_rejected", dict(RECORD, decision="rejected"))
    case("invalid_decision", dict(RECORD, decision="pending"))
    case("feature_mismatch", dict(RECORD, feature="archive"))
    case("unsupported_version", dict(RECORD, version=True))
    case("unsupported_version", dict(RECORD, version=2))
    case("invalid_test_run", dict(RECORD, test_run=" "))
    case("invalid_digest", dict(RECORD, digest="latest"))
    case("invalid_candidate", digest="latest")
    case("invalid_fields", {})
    case("invalid_json", "{")
    case("invalid_json", '{"decision":"rejected",' + json.dumps(RECORD)[1:])
    case("evidence_unavailable", None)


def check(root, cli, version):
    create(root, cli, version)
    run(root, cli, "extension", "add", "--dev", str(EXT))
    script = ".specify/extensions/sdlc/scripts/verify.py"
    if script not in (root / ".github/skills/speckit-sdlc-verify/SKILL.md").read_text():
        raise ValueError("Missing verification skill")
    before = snapshot(root)
    cases(root, script)
    acceptance.cases(root, ".specify/extensions/sdlc/scripts/acceptance.py")
    release_script = ".specify/extensions/sdlc/scripts/release.py"
    if release_script not in (root / ".github/skills/speckit-sdlc-release/SKILL.md").read_text():
        raise ValueError("Missing release skill or installed helper reference")
    release.cases(root, release_script)
    learn_script = ".specify/extensions/sdlc/scripts/learn.py"
    if learn_script not in (root / ".github/skills/speckit-sdlc-learn/SKILL.md").read_text():
        raise ValueError("Missing learn skill or installed helper reference")
    learn.cases(root, learn_script)
    if snapshot(root) != before:
        raise ValueError("Unexpected project changes")
    print("PASS", version, "15 QA evidence cases")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=RELEASES)
    parser.add_argument("--cli", default="specify")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        check(Path(tmp) / "sample", args.cli, args.version)
