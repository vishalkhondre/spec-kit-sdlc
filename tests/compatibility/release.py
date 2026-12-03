"""Exercise the release recommendation with fictional, read-only evidence."""
import json
from pathlib import Path
import subprocess
import sys

EXAMPLES = Path(__file__).resolve().parents[2] / "docs/examples"


def cases(root, script):
    folder = root / "release-evidence"
    folder.mkdir()
    plan = json.loads((EXAMPLES / "release/plan.json").read_text())
    records = {key: json.loads((EXAMPLES / "acceptance" / f"{key}.json").read_text())
               for key in ("scope", "runs", "qa", "uat")}
    digest = "sha256:" + "b" * 64

    def case(reason=None, candidate=digest, target="reading-list-production", **changes):
        args = [sys.executable, script, "--feature", "unread", "--digest", candidate,
                "--target", target]
        for key, value in {**records, "plan": plan, **changes}.items():
            path = folder / f"{key}.json"
            if value is None:
                path.unlink(missing_ok=True)
            else:
                path.write_text(json.dumps(value))
            args.extend(["--" + key, path])

        def inventory():
            return {p.name: p.read_bytes() for p in folder.iterdir()}

        before = inventory()
        result = subprocess.run(args, cwd=root, capture_output=True, text=True)
        data = json.loads(result.stdout)
        state = "blocked" if reason else "ready_for_owner_review"
        if (result.returncode != int(bool(reason)) or data["recommendation"] != state
                or (reason not in data["blockers"] if reason else data["blockers"])
                or before != inventory() or (root / "deployed").exists()):
            raise ValueError((reason, result))

    case()
    case("plan_candidate_mismatch", candidate="sha256:" + "a" * 64)
    case("qa:invalid_candidate", candidate="latest")
    case("target_missing_or_mismatched", target="another-target")
    case("target_missing_or_mismatched", target="")
    case("missing_plan", plan=None)
    case("invalid_plan", plan=dict(plan, version=True))
    case("plan_candidate_mismatch", plan=dict(plan, feature="other"))
    case("qa:digest_mismatch", qa=dict(records["qa"], digest="sha256:" + "a" * 64))
    case("uat:uat_candidate_mismatch", uat=dict(records["uat"], digest="sha256:" + "a" * 64))
    case("missing_release_owner", plan=dict(plan, owner=" "))
    case("release_not_approved", plan=dict(plan, decision="pending"))
    case("missing_rollback", plan={k: v for k, v in plan.items() if k != "rollback"})
    case("invalid_rollback_fields", plan=dict(plan, rollback={"digest": digest}))
    for field in ("trigger", "procedure", "verification"):
        case("missing_rollback_" + field, plan=dict(plan, rollback={**plan["rollback"], field: ""}))
    for previous in (digest, "latest"):
        case("invalid_rollback_digest", plan=dict(plan, rollback=dict(plan["rollback"], digest=previous)))
    for key in ("scope", "runs", "qa"):
        case("missing_or_unreadable_" + key, **{key: None})
    case("qa:qa_rejected", qa=dict(records["qa"], decision="rejected"))
    case("uat:pending", uat=None)
    case("uat:invalid_uat", uat=records["qa"])
    case("uat:rejected", uat=dict(records["uat"], decision="rejected"))
    case(plan=dict(plan, rollback=dict(plan["rollback"], procedure="touch deployed")))
    print("PASS release blockers, separate approvals and inert rollback text")
