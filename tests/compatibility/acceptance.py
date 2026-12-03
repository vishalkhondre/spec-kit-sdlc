"""Exercise the published functional acceptance records without a live service."""
import copy
import json
from pathlib import Path
import subprocess
import sys

EXAMPLES = Path(__file__).resolve().parents[2] / "docs/examples/acceptance"


def cases(root, script):
    original = {key: json.loads((EXAMPLES / f"{key}.json").read_text())
                for key in ("scope", "runs", "qa", "uat")}
    digest = "sha256:" + "b" * 64

    def case(expected_qa="match", expected_uat="accepted", candidate=digest, **changes):
        records = dict(original, **changes)
        args = [sys.executable, script, "--feature", "unread", "--digest", candidate]
        for key, value in records.items():
            if value is None:
                continue
            path = root / f"{key}.json"
            path.write_text(json.dumps(value))
            args.extend(["--" + key, path])
        result = subprocess.run(args, cwd=root, text=True, capture_output=True)
        passed = expected_qa == "match" and expected_uat == "accepted"
        expected = {"qa": expected_qa, "uat": expected_uat, "accepted": passed}
        if result.returncode != int(not passed) or json.loads(result.stdout) != expected:
            raise ValueError((expected, result))

    case()
    case("invalid_candidate", "invalid_candidate", candidate="latest")
    case("unresolved_failure", runs=[dict(original["runs"][0], digest=digest)])
    case("candidate_mismatch", runs=original["runs"][:1])
    case("invalid_run", runs=original["runs"] * 2)
    case("invalid_scope", scope=dict(feature="unread", criteria={}))
    case("missing_runs", runs=[])
    case("unexpected_or_duplicate_test", runs=[dict(original["runs"][1],
         results=[original["runs"][1]["results"][0]] * 2)])
    case("incomplete_candidate_coverage",
         scope=dict(feature="unread", criteria={"AC-1": ["TC-01", "TC-03"], "AC-2": ["TC-02"]}))
    for index, changes, reason in [
        (0, {"defect": None}, "missing_defect"),
        (1, {"defect": "BUG-8"}, "broken_retest_link"),
        (1, {"retest_of": None}, "broken_retest_link"),
        (1, {"result": "fail"}, "unresolved_failure"),
        (1, {"test": "TC-99"}, "unexpected_or_duplicate_test"),
    ]:
        runs = copy.deepcopy(original["runs"])
        runs[index]["results"][1].update(changes)
        case(reason, runs=runs)
    case("qa_rejected", qa=dict(original["qa"], decision="rejected"))
    case("qa_run_mismatch", qa=dict(original["qa"], test_run="qa-17"))
    case("digest_mismatch", qa=dict(original["qa"], digest=original["runs"][0]["digest"]))
    case(expected_uat="pending", uat=None)
    case(expected_uat="invalid_uat", uat=original["qa"])
    case(expected_uat="invalid_uat", uat=dict(original["uat"], reviewer=" "))
    case(expected_uat="uat_candidate_mismatch", uat=dict(original["uat"], digest=original["runs"][0]["digest"]))
    case(expected_uat="rejected", uat=dict(original["uat"], decision="rejected"))
    print("PASS QA history, retest, coverage and independent UAT checks")
