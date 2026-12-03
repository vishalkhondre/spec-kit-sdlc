"""Create a project-owned brief without replacing existing work."""
import argparse
from pathlib import Path
import re


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("identifier")
    fields = ("owner", "problem", "outcome", "scope", "measure")
    for key in fields:
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    if not Path(".specify").is_dir():
        parser.error("Run from a Spec Kit project root")
    slug = args.identifier
    if len(slug) > 64 or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        parser.error("Use up to 64 lowercase letters, digits and separating hyphens")
    lines = [f"# Brief — {slug}"]
    for field in fields:
        value = getattr(args, field).strip()
        if not value:
            parser.error(f"Missing {field}")
        lines.append(f"## {field.title()}\n\n{value}")
    path = Path("briefs") / (slug + ".md")
    if path.parent.is_symlink():
        parser.error("Use a project-local briefs directory")
    path.parent.mkdir(exist_ok=True)
    try:
        with path.open("x", encoding="utf-8", newline="\n") as output:
            output.write("\n\n".join(lines) + "\n")
    except FileExistsError:
        parser.exit(1, f"Existing brief preserved: {path}\n")
    print(path)


if __name__ == "__main__":
    main()
