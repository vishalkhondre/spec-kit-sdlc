"""Compare installed files and preserved project work through a bundle lifecycle."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from baseline import create, run, snapshot

ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "bundle/local.py"
MANAGED = (".specify/extensions/sdlc", ".specify/presets/sdlc-brief",
           ".specify/workflows/sdlc-feature", ".github/skills/speckit-sdlc-brief",
           ".github/skills/speckit-sdlc-verify", ".github/skills/speckit-sdlc-release",
           ".github/skills/speckit-sdlc-learn")
REGISTRIES = {".specify/.workflow-install.lock", ".specify/bundle-records.json", ".specify/extensions.yml",
              ".specify/extensions/.registry", ".specify/presets/.registry",
              ".specify/workflows/workflow-registry.json"}


def inventory(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob("*") if p.is_file()
            and not {".git", ".cache", ".backup", "__pycache__"}.intersection(p.relative_to(root).parts)
            and p.relative_to(root).as_posix() not in REGISTRIES}


def exercise(root, existing):
    if existing:
        before = create(root, "specify", "1.4.6")
        run(root, "specify", "extension", "add", "--dev", ROOT / "extension")
        owned = root / ".specify/extensions/sdlc/scripts/brief.py"
        with owned.open("a") as stream:
            stream.write("\n# Independent installation marker\n")
        (root / "briefs").mkdir()
        (root / "briefs/unread.md").write_text("Preserve my notes")
    else:
        run(root.parent, "specify", "init", root.name, "--integration", "copilot",
            "--extension", "git", "--script", "sh", "--ignore-agent-tools", "--non-interactive")
    original = inventory(root)
    installed_files = None
    for action in ("install", "install", "refresh"):
        output = run(root, sys.executable, LOCAL, action)
        current = inventory(root)
        assert not (original.items() - current.items()), original.items() - current.items()
        assert all((root / name).is_dir() for name in MANAGED), output
        if installed_files is None:
            installed_files = current
        assert current == installed_files, current.keys() ^ installed_files.keys()
    run(root, "specify", "bundle", "remove", "sdlc")
    final = inventory(root)
    assert final == original, final.keys() ^ original.keys()
    assert not json.loads((root / ".specify/bundle-records.json").read_text())["bundles"]
    extensions = json.loads((root / ".specify/extensions/.registry").read_text())["extensions"]
    assert ("sdlc" in extensions) == existing and "git" in extensions
    if existing:
        after = snapshot(root)
        for field in ("files", "branches", "active"):
            assert before[field] == after[field]
    print(root.name, len(original), len(installed_files), len(final))


def reject_drift(tmp):
    for folder in ("bundle", "extension", "preset", "workflow"):
        shutil.copytree(ROOT / folder, tmp / folder)
    manifest = tmp / "bundle/bundle.yml"
    manifest.write_text(manifest.read_text().replace('version: "0.1.0"', 'version: "9.9.9"'))
    result = subprocess.run([sys.executable, tmp / "bundle/local.py", "install"],
                            cwd=tmp, capture_output=True, text=True)
    assert result.returncode and "does not match bundle pin" in result.stderr
    assert not (tmp / ".specify").exists()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        reject_drift(tmp)
        exercise(tmp / "clean", False)
        exercise(tmp / "existing", True)
