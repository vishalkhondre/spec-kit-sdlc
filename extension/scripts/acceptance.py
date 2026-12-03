"""Check functional QA history and a separate business decision for one candidate."""
import argparse
import json
from pathlib import Path

from verify import DIGEST, unique, valid_candidate, verify_record


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def label(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def fields(value, names):
    return isinstance(value, dict) and set(value) == set(names.split())


def functional(feature, digest, scope, runs, qa):
    if (not fields(scope, "feature criteria") or scope["feature"] != feature
            or not isinstance(scope["criteria"], dict) or not scope["criteria"]):
        return "invalid_scope"
    expected = set()
    for criterion, tests in scope["criteria"].items():
        if (not label(criterion) or not isinstance(tests, list) or not tests
                or not all(map(label, tests)) or len(set(tests)) != len(tests)):
            return "invalid_scope"
        expected.update((criterion, test) for test in tests)
    if not isinstance(runs, list) or not runs:
        return "missing_runs"
    seen, failures = set(), {}
    for run in runs:
        if (not fields(run, "feature test_run digest results") or run["feature"] != feature
                or not label(run["test_run"]) or run["test_run"] in seen
                or not label(run["digest"]) or not DIGEST.fullmatch(run["digest"])
                or not isinstance(run["results"], list) or not run["results"]):
            return "invalid_run"
        seen.add(run["test_run"])
        covered = set()
        for item in run["results"]:
            if (not fields(item, "criterion test result defect retest_of")
                    or not label(item["criterion"]) or not label(item["test"])
                    or item["result"] not in ("pass", "fail")):
                return "invalid_result"
            key = item["criterion"], item["test"]
            if key not in expected or key in covered:
                return "unexpected_or_duplicate_test"
            covered.add(key)
            prior = failures.get(key)
            if prior:
                if (item["retest_of"], item["defect"]) != prior:
                    return "broken_retest_link"
            elif item["retest_of"] is not None or (item["result"] == "pass" and item["defect"] is not None):
                return "unexpected_retest"
            if item["result"] == "fail":
                if not label(item["defect"]):
                    return "missing_defect"
                failures[key] = run["test_run"], item["defect"]
            else:
                failures.pop(key, None)
    if run["digest"] != digest:
        return "candidate_mismatch"
    if failures:
        return "unresolved_failure"
    if covered != expected:
        return "incomplete_candidate_coverage"
    reason = verify_record(feature, digest, qa)
    if reason != "match":
        return reason
    return "match" if qa["test_run"] == run["test_run"] else "qa_run_mismatch"


def business(feature, digest, uat):
    if (not fields(uat, "version feature digest reviewer decision")
            or type(uat["version"]) is not int or uat["version"] != 1
            or not label(uat["reviewer"]) or uat["decision"] not in ("accepted", "rejected")):
        return "invalid_uat"
    if (uat["feature"], uat["digest"]) != (feature, digest):
        return "uat_candidate_mismatch"
    return uat["decision"]


def check(args):
    if not valid_candidate(args.feature, args.digest):
        return {"qa": "invalid_candidate", "uat": "invalid_candidate", "accepted": False}
    try:
        qa = functional(args.feature, args.digest, read(args.scope), read(args.runs), read(args.qa))
    except (ValueError, OSError, RecursionError):
        qa = "unreadable_qa_inputs"
    try:
        uat = business(args.feature, args.digest, read(args.uat)) if args.uat else "pending"
    except FileNotFoundError:
        uat = "pending"
    except (ValueError, OSError, RecursionError):
        uat = "unreadable_uat"
    return {"qa": qa, "uat": uat, "accepted": qa == "match" and uat == "accepted"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--feature", required=True)
    parser.add_argument("--digest", required=True)
    for name in ("scope", "runs", "qa", "uat"):
        parser.add_argument("--" + name, type=Path, required=name != "uat")
    result = check(parser.parse_args())
    print(json.dumps(result))
    raise SystemExit(0 if result["accepted"] else 1)
