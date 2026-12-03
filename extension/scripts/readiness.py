"""Check the project-owned decision record without changing it."""
import argparse
import json
from pathlib import Path
import re


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate field")
    return result


def label(value):
    return isinstance(value, str) and bool(value.strip()) and value.strip() == value


def evaluate(feature, record):
    if (not isinstance(record, dict) or set(record) != {"version", "feature", "questions", "decisions"}
            or type(record["version"]) is not int or record["version"] != 1
            or record["feature"] != feature or not isinstance(record["questions"], dict)
            or not isinstance(record["decisions"], dict)):
        raise ValueError("Invalid record or feature")
    questions, decisions = record["questions"], record["decisions"]
    if decisions.keys() - questions.keys():
        raise ValueError("Unknown decision")
    pending, advisory = [], []
    for key, item in questions.items():
        fields = {"criterion", "question", "owner", "alternatives", "required"}
        if (not label(key) or not isinstance(item, dict) or set(item) != fields
                or not all(label(item[k]) for k in ("criterion", "question", "owner"))
                or type(item["required"]) is not bool):
            raise ValueError("Invalid question")
        choices = item["alternatives"]
        if (not isinstance(choices, list) or len(choices) < 2 or not all(map(label, choices))
                or len(set(choices)) != len(choices)):
            raise ValueError("Invalid alternatives")
        choice = decisions.get(key)
        if choice is None:
            queue = pending if item["required"] else advisory
            queue.append({"id": key, **item})
        elif choice not in choices:
            raise ValueError("Resolution must be one of the alternatives")
    return {"status": "pending" if pending else "ready", "pending": pending, "advisory": advisory}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feature")
    feature = parser.parse_args().feature
    if len(feature) > 64 or not re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", feature):
        parser.error("Use the brief ID")
    path = Path("decisions") / (feature + ".json")
    try:
        record = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
        result = evaluate(feature, record)
    except FileNotFoundError:
        result = {"status": "pending", "reason": "Review criteria and record decisions", "path": str(path)}
    except (OSError, ValueError, RecursionError) as exc:
        result = {"status": "invalid", "reason": str(exc), "path": str(path)}
    print(json.dumps(result))
    return 0 if result["status"] == "ready" else 1


if __name__ == "__main__":
    raise SystemExit(main())
