"""Recommend a candidate for owner review without deploying or running plan text."""
import argparse
import json
from pathlib import Path

from acceptance import check, fields, label, read
from verify import DIGEST


def plan_blockers(args):
    try:
        plan = read(args.plan)
    except FileNotFoundError:
        return ["missing_plan"]
    except (ValueError, OSError, RecursionError):
        return ["unreadable_plan"]
    if (not isinstance(plan, dict) or type(plan.get("version")) is not int
            or plan["version"] != 1 or plan.keys() - {
                "version", "feature", "digest", "target", "owner", "decision", "rollback"}):
        return ["invalid_plan"]
    blockers = []
    if (plan.get("feature"), plan.get("digest")) != (args.feature, args.digest):
        blockers.append("plan_candidate_mismatch")
    if not label(args.target) or plan.get("target") != args.target:
        blockers.append("target_missing_or_mismatched")
    if not label(plan.get("owner")):
        blockers.append("missing_release_owner")
    if plan.get("decision") != "approved":
        blockers.append("release_not_approved")
    rollback = plan.get("rollback")
    if not rollback:
        blockers.append("missing_rollback")
    elif not fields(rollback, "digest trigger procedure verification"):
        blockers.append("invalid_rollback_fields")
    else:
        previous = rollback["digest"]
        if not label(previous) or not DIGEST.fullmatch(previous) or previous == args.digest:
            blockers.append("invalid_rollback_digest")
        for name in ("trigger", "procedure", "verification"):
            if not label(rollback[name]):
                blockers.append("missing_rollback_" + name)
    return blockers


def assess(args):
    result = check(args)
    blockers = plan_blockers(args)
    if result["qa"] == "unreadable_qa_inputs":
        for name in ("scope", "runs", "qa"):
            try:
                read(getattr(args, name))
            except (ValueError, OSError, RecursionError):
                blockers.append("missing_or_unreadable_" + name)
    if result["qa"] != "match":
        blockers.append("qa:" + result["qa"])
    if result["uat"] != "accepted":
        blockers.append("uat:" + result["uat"])
    return {"feature": args.feature, "digest": args.digest, "target": args.target,
            "recommendation": "blocked" if blockers else "ready_for_owner_review",
            "blockers": blockers}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for key in ("feature", "digest", "target"):
        parser.add_argument("--" + key, required=True)
    for key in ("scope", "runs", "qa", "uat", "plan"):
        parser.add_argument("--" + key, type=Path, required=True)
    report = assess(parser.parse_args())
    print(json.dumps(report))
    raise SystemExit(1 if report["blockers"] else 0)
