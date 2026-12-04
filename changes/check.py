"""Check a reviewed, committed change against its declared scope. Never execute evidence."""
import argparse
import json
from pathlib import Path
import re
import subprocess


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout.decode()


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate_field")
    return result


def label(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def changed(base, head):
    if git("rev-parse", "--show-prefix").strip():
        raise ValueError("run_from_project_root")
    if git("status", "--porcelain", "--untracked-files=all", "--ignore-submodules=none"):
        raise ValueError("uncommitted_work")
    if not re.fullmatch(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", base) or base == head:
        raise ValueError("invalid_base")
    if git("merge-base", base, head).strip() != base:
        raise ValueError("base_not_ancestor")
    raw = git("diff", "--raw", "--ignore-submodules=none", "--no-renames", "-z", base, head, "--")
    if not raw:
        raise ValueError("empty_change")
    parts = raw.split("\0")[:-1]
    paths = set()
    for meta, path in zip(parts[::2], parts[1::2], strict=True):
        old, new, _, _, status = meta.split()
        if (old, new, status) not in ((":100644", "100644", "M"), (":000000", "100644", "A")):
            raise ValueError("structural_change")
        paths.add(path)
    return paths


def evaluate(base, head, record):
    common = {"issue", "reviewer", "base", "head", "route", "impact", "paths", "validation"}
    if not isinstance(record, dict) or not all(label(record.get(k)) for k in common - {"paths"}):
        raise ValueError("missing_review_evidence")
    if (record["base"], record["head"]) != (base, head):
        raise ValueError("stale_review")
    scope = record.get("paths")
    if (not isinstance(scope, list) or not scope or not all(map(label, scope))
            or len(set(scope)) != len(scope) or set(scope) != changed(base, head)):
        raise ValueError("scope_changed")
    if record["route"] == "docs":
        if set(record) != common or record["impact"] != "prose_only":
            raise ValueError("behaviour_or_unknown_impact")
        for path in scope:
            if path != "README.md" and not (path.startswith("docs/") and path.endswith(".md")):
                raise ValueError("non_documentation_change")
            for revision in (base, head):
                if git("ls-tree", "-z", revision, "--", ":(literal)" + path):
                    text = git("show", f"{revision}:{path}")
                    if "\0" in text or re.search(r"(?m)^(?:[ \t]*(?:```|~~~|<|---|:::)|    |\t)", text):
                        raise ValueError("requires_document_review")
        return ["review_text", "check_links", "build_docs"]
    if record["route"] != "bugfix" or record["impact"] != "restore_existing":
        raise ValueError("behaviour_or_unknown_impact")
    if not label(record.get("bug_run")):
        raise ValueError("missing_bug_review")
    if set(record) != common | {"bug_run", "reproduction"}:
        raise ValueError("missing_reproduction_or_retest")
    evidence = record["reproduction"]
    if (not isinstance(evidence, dict) or set(evidence) != {"test", "failed_on_base", "passed_on_head"}
            or not all(map(label, evidence.values()))
            or evidence["failed_on_base"] == evidence["passed_on_head"]):
        raise ValueError("missing_reproduction_or_retest")
    return ["native_bug_review", "regression_test", "affected_suite", "applicable_qa_uat_release_checks"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base", required=True)
    parser.add_argument("--record", required=True, type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.record.read_text(encoding="utf-8"), object_pairs_hook=unique)
        revision = git("rev-parse", "HEAD").strip()
        checks = evaluate(args.base, revision, data)
        print(json.dumps({"route": data["route"], "issue": data["issue"], "head": revision,
                          "base": args.base, "required_checks": checks}))
    except (ValueError, OSError, RecursionError, subprocess.CalledProcessError) as exc:
        print(json.dumps({"route": "full_review", "reason": str(exc)}))
        raise SystemExit(1)
