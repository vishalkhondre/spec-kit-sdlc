# Onboard an existing application

Before proposing a change, record the behaviour you can point to in the current project. The standalone workflow checks references and creates `APPLICATION.md` once. It does not install a bundle, create a feature branch or execute the test commands it records.

## Collect observations

Work in a copy of an existing Spec Kit project. Set `toolkit` to the absolute path of your Spec Kit SDLC checkout. Use Python 3.12, Bash and a [tested Spec Kit CLI](compatibility.md). The [quickstart sandbox](quickstart.md#1-set-up-a-sandbox) sets up a disposable project where you can use `toolkit="$work/toolkit"`.

Read the public entry points, implementation and test instructions. For this example, assume `reading.py` contains the following filter.

```python
def unread(books):
    return [b for b in books if not b['read']]
```

Its README.md contains a line saying `Run python -m unittest`. The filter preserves order, but the code alone cannot tell us whether readers depend on that order.

Create `onboarding.json` in the application root, or review the existing file before editing. Use one or more entries per section. An empty list is allowed for inferences.

```json
{
  "interfaces": [
    {"text": "unread takes a list", "file": "reading.py", "anchor": "def unread"}
  ],
  "architecture": [
    {"text": "Filter in memory", "file": "reading.py", "anchor": "return ["}
  ],
  "tests": [
    {"text": "python -m unittest", "file": "README.md", "anchor": "unittest"}
  ],
  "inferences": [
    {"text": "Order matters", "file": "reading.py", "anchor": "return ["}
  ]
}
```

Each anchor is a literal substring that must match exactly one line in the named UTF-8 project file. Test commands must also appear on that line. Choose a more specific anchor if several lines match. Use project-relative paths without parent traversal or symlinks.

## Run and review

From the application root, run the workflow from the checkout.

```bash
specify workflow run "$toolkit/onboarding/workflow.yml" --json
```

Open `APPLICATION.md` and follow the source links. Each inferred decision is marked **Review required**. Confirm those decisions with a maintainer before relying on them in a [brief](commands.md#create-a-brief). A matching reference cannot prove an interpretation or establish that tests passed. Record the source commit alongside your review because line numbers can move.

Edit the inventory and run the same command again. The workflow validates the inputs again and preserves the existing file. To inspect a new draft without writing it, run the following command.

```bash
python "$toolkit/onboarding/inventory.py" --preview
```

Compare the draft with the maintained document and apply changes manually. If a reference no longer resolves, correct the observation and rerun. The workflow leaves existing documents in place even on failure. Spec Kit maintains its own workflow run history.
