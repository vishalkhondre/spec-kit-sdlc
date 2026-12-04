"""Run a real failing regression, correction and docs-only change in a temporary repository."""
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile

from baseline import run

CHECK = Path(__file__).resolve().parents[2] / "changes/check.py"


def exercise(tmp):
    root = tmp / "app"
    root.mkdir()
    source = root / "reading.py"
    readme = root / "README.md"
    record = tmp / "review.json"

    def git(*args):
        return run(root, "git", *args)

    def commit(message):
        git("add", ".")
        git("commit", "-qm", message)
        return git("rev-parse", "HEAD")

    def check(data, reason=None):
        record.write_text(json.dumps(data))
        result = subprocess.run([sys.executable, CHECK, "--base", data["base"], "--record", record],
                                cwd=root, text=True, capture_output=True)
        report = json.loads(result.stdout)
        expected = "full_review" if reason else data["route"]
        if (result.returncode != int(bool(reason)) or report["route"] != expected
                or report.get("reason") != reason):
            raise ValueError((reason, result))

    git("init", "-qb", "main")
    git("config", "user.name", "Fixture")
    git("config", "user.email", "fixture@example.invalid")
    git("config", "commit.gpgsign", "false")
    readme.write_text("# Reading list\n")
    source.write_text("def unread(items):\n    return items\n")
    (root / "test_filter.py").write_text(
        "from reading import unread\nassert unread([True, False]) == [False], 'finished item shown'\n")
    base = commit("Broken filter")
    test = [sys.executable, "-B", "test_filter.py"]
    failure = subprocess.run(test, cwd=root, capture_output=True, text=True)
    if failure.returncode != 1 or "AssertionError: finished item shown" not in failure.stderr:
        raise ValueError(failure)
    source.write_text("def unread(items):\n    return [done for done in items if not done]\n")
    fixed = commit("Restore unread filter")
    run(root, *test)
    guide = (CHECK.parents[1] / "docs/small-changes.md").read_text(encoding="utf-8")
    fix = json.loads(re.search(r"```json\n(.*?)\n```", guide, re.S).group(1))
    fix.update(base=base, head=fixed)
    check(dict(fix, bug_run=""), "missing_bug_review")
    check(dict(fix, reproduction=dict(fix["reproduction"], passed_on_head="failure-41")),
          "missing_reproduction_or_retest")
    check(fix)
    check({k: v for k, v in fix.items() if k != "reproduction"}, "missing_reproduction_or_retest")
    check(dict(fix, reproduction={}), "missing_reproduction_or_retest")
    check(dict(fix, impact="new_behaviour"), "behaviour_or_unknown_impact")
    readme.write_text("# Reading list\nThe filter hides finished titles.\n")
    check(fix, "uncommitted_work")
    head = commit("Clarify the guide")
    docs = dict(issue="READ-44", reviewer="Maintainer", route="docs", impact="prose_only",
                base=fixed, head=head, paths=["README.md"], validation="docs-43")
    check(docs)
    check(fix, "stale_review")
    check(dict(docs, base=base), "scope_changed")
    check(dict(docs, base=base, paths=["reading.py", "README.md"]), "non_documentation_change")
    check(dict(docs, impact="unknown"), "behaviour_or_unknown_impact")
    readme.write_text("# Example\n```python\nprint(42)\n```\n")
    example = commit("Introduce executable example")
    check(dict(docs, base=head, head=example), "requires_document_review")
    readme.unlink()
    deleted = commit("Remove guide")
    check(dict(docs, base=example, head=deleted), "structural_change")
    print("PASS regression, documentation, stale review and scope escalation")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        exercise(Path(tmp))
