"""Check a version 1 QA record against independently supplied build metadata."""
import argparse
import json
from pathlib import Path
import re

FIELDS = {"version", "feature", "digest", "test_run", "decision"}
DIGEST = re.compile(r"sha256:[0-9a-f]{64}")


def unique(pairs):
    record = dict(pairs)
    if len(pairs) != len(record):
        raise ValueError("duplicate_key")
    return record


def valid_candidate(feature, digest):
    return bool(feature.strip() and feature == feature.strip() and DIGEST.fullmatch(digest))


def verify(feature, digest, path):
    if not valid_candidate(feature, digest):
        return "invalid_candidate"
    try:
        record = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    except OSError:
        return "evidence_unavailable"
    except (ValueError, RecursionError):
        return "invalid_json"
    return verify_record(feature, digest, record)


def verify_record(feature, digest, record):
    if not valid_candidate(feature, digest):
        return "invalid_candidate"
    if not isinstance(record, dict) or set(record) != FIELDS:
        return "invalid_fields"
    if type(record["version"]) is not int or record["version"] != 1:
        return "unsupported_version"
    for key in sorted(FIELDS - {"version"}):
        value = record[key]
        if not isinstance(value, str) or not value or value != value.strip():
            return "invalid_" + key
    if not DIGEST.fullmatch(record["digest"]):
        return "invalid_digest"
    if record["feature"] != feature:
        return "feature_mismatch"
    if record["digest"] != digest:
        return "digest_mismatch"
    if record["decision"] not in ("approved", "rejected"):
        return "invalid_decision"
    if record["decision"] != "approved":
        return "qa_rejected"
    return "match"


class Parser(argparse.ArgumentParser):
    def error(self, message):
        print(json.dumps({"matched": False, "reason": "invalid_arguments", "detail": message}))
        self.exit(2)


if __name__ == "__main__":
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--feature", required=True)
    parser.add_argument("--digest", required=True)
    parser.add_argument("--evidence", required=True, type=Path)
    args = parser.parse_args()
    reason = verify(args.feature, args.digest, args.evidence)
    print(json.dumps({"matched": reason == "match", "reason": reason}))
    raise SystemExit(0 if reason == "match" else 1)
