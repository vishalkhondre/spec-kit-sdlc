"""Check the built site and execute the quickstart against a disposable project."""
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import shutil
import subprocess
import tempfile
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a" and attrs.get("href"):
            self.targets.append(attrs["href"])


def check_site():
    pages = {}
    for path in SITE.rglob("index.html"):
        parser = Links()
        parser.feed(path.read_text(encoding="utf-8"))
        pages[path] = parser
    for name in ("index", "quickstart", "changelog", "compatibility"):
        if SITE / ("index.html" if name == "index" else name + "/index.html") not in pages:
            raise ValueError(f"Missing page {name}")
    for page, parsed in pages.items():
        for link in parsed.targets:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            dest = (page.parent / unquote(url.path)).resolve() if url.path else page
            if dest.is_dir():
                dest /= "index.html"
            if not dest.is_relative_to(SITE) or not dest.is_file():
                raise ValueError(f"{page}: missing link {link}")
            if url.fragment and dest in pages and unquote(url.fragment) not in pages[dest].ids:
                raise ValueError(f"{page}: missing anchor {link}")
    print(f"Checked internal links and anchors across {len(pages)} pages")


def check_history(demo):
    docs = ROOT / "docs"

    def record(name):
        return json.loads((docs / "examples" / name).read_text(encoding="utf-8"))

    failed, passed = record("acceptance/runs.json")
    qa = record("acceptance/qa.json")
    plan = record("release/plan.json")
    first = record("outcomes/initial.json")
    later = record("outcomes/regression.json")
    if demo["test_run"] in {failed["test_run"], passed["test_run"]}:
        raise ValueError("Practice approval reused a walkthrough run ID")
    evidence = (docs / "evidence.md").read_text(encoding="utf-8")
    if demo != json.loads(re.search(r"```json\n(.*?)\n```", evidence, re.S).group(1)):
        raise ValueError("Quickstart and evidence guide disagree")
    if (failed["test_run"] != "qa-17" or passed["test_run"] != "qa-18"
            or qa["test_run"] != passed["test_run"] or qa["decision"] != "approved"):
        raise ValueError("Only the successful retest should be approved")
    for run, result, previous in [(failed, "fail", None), (passed, "pass", "qa-17")]:
        case = [r for r in run["results"] if r["test"] == "TC-02"]
        if len(case) != 1 or (case[0]["result"], case[0]["defect"], case[0]["retest_of"]) != (
                result, "BUG-7", previous):
            raise ValueError("Broken BUG-7 history")
    if len({demo["digest"], failed["digest"], passed["digest"], plan["rollback"]["digest"]}) != 4:
        raise ValueError("Practice, failed, passed and recovery builds must differ")
    for item in (qa, record("acceptance/uat.json"), plan, first, later):
        if item["feature"] != "unread" or item["digest"] != passed["digest"]:
            raise ValueError("Candidate changed after retest")
    if first["deployment"] != "deploy-42" or later["deployment"] != first["deployment"] or (
            later["follow_up"]["reference"] != "READ-43"):
        raise ValueError("Broken deployment history")


def example():
    guide = (ROOT / "docs/quickstart.md").read_text(encoding="utf-8")
    setup, write, approved, rejected = re.findall(r"```bash\n(.*?)\n```", guide, re.S)
    # Skip remote installation. The compatibility suite exercises Spec Kit itself.
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp)
        installed = project / ".specify/extensions/sdlc"
        shutil.copytree(ROOT / "extension", installed)
        for command, code, reason in [(write, 0, None), (approved, 0, "match"),
                                      (rejected, 1, "digest_mismatch")]:
            result = subprocess.run(["bash", "-eu", "-c", command], cwd=project,
                                    capture_output=True, text=True)
            if result.returncode != code:
                raise ValueError(result)
            if reason and json.loads(result.stdout) != {"matched": code == 0, "reason": reason}:
                raise ValueError(result.stdout)
        if not (project / "briefs/unread.md").is_file():
            raise ValueError("Missing example brief")
        check_history(json.loads((project / "qa.json").read_text(encoding="utf-8")))
        outcomes = (ROOT / "docs/outcomes.md").read_text(encoding="utf-8")
        command = re.search(r"```bash\n(.*?)\n```", outcomes, re.S).group(1)
        (project / "toolkit").symlink_to(ROOT, target_is_directory=True)
        result = subprocess.run(["bash", "-eu", "-c", 'work="$PWD"\n' + command],
                                cwd=project, capture_output=True, text=True, check=True)
        reports = [json.loads(line) for line in result.stdout.splitlines()]
        if [r["status"] for r in reports] != ["met", "follow_up_required"]:
            raise ValueError(reports)
        for report in reports:
            if not (project / report["path"]).is_file():
                raise ValueError(report)
    print("Brief, QA examples and both production observations passed")


def decisions():
    guide = (ROOT / "docs/commands.md").read_text(encoding="utf-8")
    section = guide.split("## Check feature readiness", 1)[1].split("\n## ", 1)[0]
    review = json.loads(re.search(r"```json\n(.*?)\n```", section, re.S).group(1))
    command = re.search(r"```bash\n(.*?)\n```", section, re.S).group(1)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        shutil.copytree(ROOT / "extension", root / ".specify/extensions/sdlc")
        path = root / "decisions/unread.json"
        path.parent.mkdir()
        for code, status in [(1, "pending"), (0, "ready")]:
            path.write_text(json.dumps(review))
            result = subprocess.run(["bash", "-eu", "-c", command], cwd=root,
                                    capture_output=True, text=True)
            data = json.loads(result.stdout)
            if (result.returncode != code or data["status"] != status
                    or [item["id"] for item in data["advisory"]] != ["tone"]):
                raise ValueError(result)
            review["decisions"]["empty"] = "Show a message"
    print("Pending and resolved decision examples passed")


def acceptance():
    guide = (ROOT / "docs/acceptance.md").read_text(encoding="utf-8")
    command = re.search(r"```bash\n(.*?)\n```", guide, re.S).group(1)
    for variant, status, code in [(command, "accepted", 0),
                                  (command.split(" --uat ")[0], "pending", 1),
                                  (command.replace("/uat.json", "/qa.json"), "invalid_uat", 1)]:
        result = subprocess.run(["bash", "-eu", "-c", variant], cwd=ROOT,
                                capture_output=True, text=True)
        expected = {"qa": "match", "uat": status, "accepted": code == 0}
        if result.returncode != code or json.loads(result.stdout) != expected:
            raise ValueError(result)
    print("Accepted, missing and substituted UAT examples passed")


def release():
    guide = (ROOT / "docs/release.md").read_text(encoding="utf-8")
    command = re.search(r"```bash\n(.*?)\n```", guide, re.S).group(1)
    for target, code, blockers in [("reading-list-production", 0, []),
                                  ("reading-list-test", 1, ["target_missing_or_mismatched"])]:
        variant = command.replace("reading-list-production", target)
        result = subprocess.run(["bash", "-eu", "-c", variant], cwd=ROOT,
                                capture_output=True, text=True)
        report = json.loads(result.stdout)
        if result.returncode != code or report["blockers"] != blockers or report["target"] != target:
            raise ValueError(result)
    print("Release recommendation and target mismatch passed")


if __name__ == "__main__":
    check_site()
    example()
    decisions()
    acceptance()
    release()
