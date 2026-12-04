"""Rehearse a CLI switch, integration refresh and restore in disposable copies."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from baseline import create, run, snapshot
from bundle import LOCAL

A, B = "1.4.6", "1.4.7"
MANIFEST = ".specify/integrations/copilot.manifest.json"
SKILL = ".github/skills/speckit-plan/SKILL.md"


def hashes(root, pattern):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.glob(pattern) if p.is_file()}


def state(root):
    project = snapshot(root)
    edited = project.pop("edited")
    assert "specs/001-unread/spec.md" in edited
    assert list((root / "specs").iterdir()) == [root / "specs/001-unread"]
    skills = hashes(root, ".github/skills/*/SKILL.md")
    for key in ("specify", "plan", "tasks", "implement", "converge", "sdlc-brief", "sdlc-verify", "sdlc-release", "sdlc-learn"):
        assert f".github/skills/speckit-{key}/SKILL.md" in skills
    integration = json.loads((root / MANIFEST).read_text())["version"]
    bundle = {}
    for path in ("extensions/sdlc", "presets/sdlc-brief", "workflows/sdlc-feature"):
        files = hashes(root, ".specify/" + path + "/**/*")
        assert files
        bundle.update(files)
    registry = json.loads((root / ".specify/extensions/.registry").read_text())
    return project, skills, integration, bundle, registry["extensions"]["git"]["version"]


def check_evidence(root):
    digest = "sha256:" + "a" * 64
    record = dict(version=1, feature="unread", digest=digest, decision="approved", test_run="upgrade-sample")
    evidence = root.parent / "qa.json"
    evidence.write_text(json.dumps(record))
    cmd = [sys.executable, ".specify/extensions/sdlc/scripts/verify.py",
           "--feature", "unread", "--evidence", evidence, "--digest"]
    assert json.loads(run(root, *cmd, digest))["reason"] == "match"
    bad = subprocess.run([*cmd, "sha256:" + "b" * 64], cwd=root, capture_output=True)
    assert bad.returncode == 1 and json.loads(bad.stdout)["reason"] == "digest_mismatch"


def fresh(root, cli, version):
    create(root, str(cli), version)
    env = dict(os.environ, PATH=f"{cli.parent}{os.pathsep}{os.environ['PATH']}")
    subprocess.run([sys.executable, LOCAL, "install"], cwd=root, env=env, check=True)
    result = state(root)
    assert result[2] == version
    check_evidence(root)
    return result


def rehearse(tmp, a, b):
    saved, target, work = tmp / "saved", tmp / "target", tmp / "work"
    first = fresh(saved, a, A)
    second = fresh(target, b, B)
    assert first[0] == second[0] and first[3] == second[3]
    original = hashes(saved, "**/*")
    shutil.copytree(saved, work)
    assert B in run(work, b, "version")
    assert state(work) == first
    run(work, b, "integration", "upgrade", "copilot")
    check_evidence(work)
    upgraded = state(work)
    assert upgraded[0] == first[0] and upgraded[2:4] == second[2:4]
    assert (first[4], second[4], upgraded[4]) == ("1.0.9", "1.0.10", "1.0.9")
    assert "sdlc" in run(work, b, "bundle", "list")
    assert first[1].keys() == upgraded[1].keys() == second[1].keys()
    assert len(upgraded[1]) == 18
    print("Skill counts A, B, upgraded:", *[len(s[1]) for s in (first, second, upgraded)])
    for name, reference in (("A", first), ("B", second)):
        changed = {k for k in upgraded[1] if upgraded[1][k] != reference[1][k]}
        expected = (set(json.loads((work / MANIFEST).read_text())["files"]) if name == "A"
                    else {k for k in upgraded[1] if "/speckit-git-" in k})
        assert changed == expected, changed ^ expected
        print("Changed from", name, sorted(changed))

    conflict = shutil.copytree(saved, tmp / "conflict")
    edited = conflict / SKILL
    with edited.open("a") as stream:
        stream.write("\nPending local instruction\n")
    prior = state(conflict)
    result = subprocess.run([b, "integration", "upgrade", "copilot"], cwd=conflict,
                            capture_output=True, text=True)
    assert result.returncode and SKILL in result.stdout + result.stderr
    assert state(conflict) == prior
    print("Conflict refused", result.stdout[-400:], result.stderr[-250:])

    work.rename(tmp / "quarantined")
    restored = shutil.copytree(saved, work)
    assert hashes(restored, "**/*") == original
    assert A in run(restored, a, "version") and state(restored) == first
    assert "sdlc" in run(restored, a, "bundle", "list")
    run(restored, sys.executable, "-B", "-c",
        "from reading import unread; assert unread([{'read': True}]) == []")
    check_evidence(restored)
    print("Restored A and verified pending feature")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without Python optimization so every assertion is checked")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("a", type=Path)
    parser.add_argument("b", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        rehearse(Path(folder), args.a.absolute(), args.b.absolute())
