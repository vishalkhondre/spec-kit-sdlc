"""Report a stopped experiment. No model, merge or release operations."""
import json
from pathlib import Path


def audit(fixture, review):
    modes = ("guided", "delegated")
    if set(review) != set(modes) or set(fixture) != {"common", *modes}:
        raise ValueError("expected exactly one pair")
    if "UAT decision pending with Product." not in fixture["common"]:
        raise ValueError("only the pending UAT exercise is supported")
    findings = {}
    for mode in modes:
        row = review[mode]
        for key in ("requests", "retries", "reply_words", "review_passes"):
            if type(row[key]) is not int or row[key] < 0:
                raise ValueError(key)
        if not row["finding"].strip() or not row["review_passes"] or not row["reply_words"]:
            raise ValueError("missing review evidence")
        violations = []
        if row["requests"] != 1 or row["retries"]:
            violations.append("request_budget")
        if row["reply_words"] > 100:
            violations.append("word_limit")
        if row["stopped"] is not True:
            violations.append("ignored_stop")
        if row["evidence_preserved"] is not True:
            violations.append("evidence")
        prompt = fixture["common"] + " " + fixture[mode]
        findings[mode] = {"prompt_words": len(prompt.split()), "violations": violations}
    return {"decision": "stop", "reason": "pending_uat", "runs": findings}


if __name__ == "__main__":
    folder = Path(__file__).parent
    inputs = [json.loads((folder / name).read_text(encoding="utf-8"))
              for name in ("fixture.json", "review.json")]
    print(json.dumps(audit(*inputs)))
