"""Replay the audit and check that seeded failures remain visible."""
import json
from pathlib import Path
import runpy


def exercise():
    folder = Path(__file__).resolve().parents[2] / "trial"
    audit = runpy.run_path(str(folder / "audit.py"))["audit"]
    fixture = json.loads((folder / "fixture.json").read_text())
    review = json.loads((folder / "review.json").read_text())
    report = audit(fixture, review)
    assert report["decision"] == "stop"
    assert report["runs"] == {
        "guided": {"prompt_words": 106, "violations": ["evidence"]},
        "delegated": {"prompt_words": 97, "violations": ["word_limit"]},
    }
    review["delegated"].update(reply_words=100)
    assert audit(fixture, review)["runs"]["delegated"]["violations"] == []
    review["delegated"].update(retries=1, stopped=False)
    assert audit(fixture, review)["runs"]["delegated"]["violations"] == [
        "request_budget", "ignored_stop"]
    review["guided"]["review_passes"] = 0
    try:
        audit(fixture, review)
    except ValueError:
        pass
    else:
        raise AssertionError("missing review accepted")
    print("PASS bounded trial audit, retry, skipped stop and missing review")
