"""Verify additive preset behaviour with the native resolver and feature script."""
import argparse
from pathlib import Path
import tempfile

from baseline import RELEASES, create, run, snapshot

PRESET = Path(__file__).resolve().parents[2] / "preset"
MARKER = "## Delivery brief"


def check(root, cli, version):
    original = create(root, cli, version)
    scripts = ".specify/scripts/bash/"

    def template():
        return run(root, "bash", scripts + "resolve-template.sh", "spec-template")

    native = template()
    if MARKER in native:
        raise ValueError("Conflicting native brief section")
    for attempt in range(2):
        if attempt:
            run(root, cli, "preset", "remove", "sdlc-brief")
        run(root, cli, "preset", "add", "--dev", str(PRESET))
        composed = template()
        if not composed.startswith(native) or composed.count(MARKER) != 1:
            raise ValueError("Preset replaced native content or duplicated a section")

    run(root, "bash", scripts + "create-new-feature.sh", "--number", "2",
        "--short-name", "archive", "Archive books")
    spec = root / "specs/002-archive/spec.md"
    if spec.read_text().count(MARKER) != 1:
        raise ValueError("New specification missing the composed section")
    brief = root / "briefs/archive.md"
    brief.parent.mkdir()
    brief.write_text("# Brief — archive\n")
    link = spec.read_text().split(MARKER)[1].split("](")[1].split(")")[0]
    if (spec.parent / link.replace("BRIEF-ID", "archive")).resolve() != brief:
        raise ValueError("Broken relative link")
    override = root / ".specify/templates/overrides/spec-template.md"
    override.parent.mkdir(exist_ok=True)
    override.write_text("# Project-owned template\n")
    if template() != override.read_text().strip():
        raise ValueError("Local override lost precedence")
    override.unlink()
    run(root, cli, "preset", "remove", "sdlc-brief")
    if template() != native or snapshot(root)["files"] != original["files"]:
        raise ValueError("Removal did not preserve native behaviour or project files")
    print("PASS", version, "native, install, reinstall, generation, link, override, removal")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=RELEASES)
    parser.add_argument("--cli", default="specify")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        check(Path(tmp) / "sample", args.cli, args.version)
