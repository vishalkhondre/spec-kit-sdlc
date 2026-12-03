"""Turn maintainer observations into a source-linked, create-only inventory."""
import argparse
from html import escape
import json
from pathlib import Path
from urllib.parse import quote

SECTIONS = {"interfaces": "Interfaces", "architecture": "Architecture",
            "tests": "Test commands", "inferences": "Inferred decisions requiring review"}


def unique(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate field")
    return fields


def render(root):
    data = json.loads((root / "onboarding.json").read_text(encoding="utf-8"),
                      object_pairs_hook=unique)
    if not isinstance(data, dict) or set(data) != set(SECTIONS):
        raise ValueError("Expected interfaces, architecture, tests and inferences")
    lines = ["# Existing application", "", "Check the cited sources before proposing a change."]
    for key, heading in SECTIONS.items():
        entries = data[key]
        if not isinstance(entries, list) or (not entries and key != "inferences"):
            raise ValueError(f"Expected a list of observations for {key}")
        lines.extend(["", "## " + heading, ""])
        if not entries:
            lines.append("No inferences recorded.")
        for entry in entries:
            if (not isinstance(entry, dict) or set(entry) != {"text", "file", "anchor"}
                    or not all(isinstance(v, str) and v.strip() and v.splitlines() == [v]
                               for v in entry.values())):
                raise ValueError(f"Expected text, file and anchor for {key}")
            path = Path(entry["file"])
            source = root / path
            if (path.is_absolute() or ".." in path.parts or source.resolve() != source
                    or not source.is_file()):
                raise ValueError(f"Expected a project file: {path}")
            content = source.read_text(encoding="utf-8").splitlines()
            hits = [i for i, line in enumerate(content, 1) if entry["anchor"] in line]
            if len(hits) != 1:
                raise ValueError(f"Expected one matching line in {path}, found {len(hits)}")
            if key == "tests" and entry["text"] not in content[hits[0] - 1]:
                raise ValueError(f"Test command absent from cited line in {path}")
            link = "./" + quote(path.as_posix()) + f"#L{hits[0]}"
            prefix = "**Review required** — " if key == "inferences" else ""
            text = escape(entry["text"])
            lines.append(f"- {prefix}<code>{text}</code> ([source]({link}))")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="Print the current draft without writing")
    args = parser.parse_args()
    try:
        draft = render(Path.cwd())
        if args.preview:
            print(draft, end="")
            return
        destination = Path("APPLICATION.md")
        if destination.is_symlink() or (destination.exists() and not destination.is_file()):
            raise ValueError("Expected a regular APPLICATION.md")
        try:
            with destination.open("x", encoding="utf-8") as stream:
                stream.write(draft)
        except FileExistsError:
            print("Preserved APPLICATION.md. Use --preview to compare the current draft.")
        else:
            print("Created APPLICATION.md. Review inferred decisions with a maintainer.")
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
