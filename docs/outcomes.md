# Compare production results with the brief

After the project owner deploys a build, use `speckit.sdlc.learn` to record what happened. A [release recommendation](release.md) provides no evidence that a deployment took place. Obtain the actual deployment ID, environment, artifact digest and observations from the people and systems responsible.

## Walk through two observations

Continue in the [quickstart project](quickstart.md#2-write-a-brief) with the original `unread` brief and extension 0.5.0. These records are fictional. Both refer to the same deployment, so the second observation can challenge the first without erasing it.

```bash
records="$work/toolkit/docs/examples/outcomes"
python .specify/extensions/sdlc/scripts/learn.py --record "$records/initial.json"
python .specify/extensions/sdlc/scripts/learn.py --record "$records/regression.json"
```

| Observation | Evidence and comparison | Saved status |
| --- | --- | --- |
| [Initial review](examples/outcomes/initial.json) | The mixed-list smoke test passed, monitoring recorded zero errors and all 12 sample lists met the brief's measure. | `met` |
| [Later regression](examples/outcomes/regression.json) | A restored list showed a finished title. Monitoring recorded eight errors. The reading team linked READ-43 to reproduce the problem and add a regression test. | `follow_up_required` |

Open `briefs/outcomes/unread/initial.json` and `briefs/outcomes/unread/regression.json`. Each file includes the brief path, a SHA-256 fingerprint of the brief at capture time, the submitted evidence and the resulting status. The original brief stays unchanged. Reusing an observation ID fails without overwriting existing work. Use a new ID for a later review or correction.

## Record your own results

Copy the example structure into a separate input file. Use a lowercase brief ID and observation ID with digits and separating hyphens, at most 64 characters each. Supply the exact text of the brief's single `## Measure` section. If the measure changed since deployment, review the original revision with the owner before recording a comparison.

- Record the deployment, target, SHA-256 digest and accountable owner. Use named smoke checks with `pass` or `fail` and health signals with `healthy` or `degraded`. Include evidence for every entry.
- Record what was observed and the owner's assessment of the measure as `met`, `missed` or `unknown`. Use null for an unavailable result and `unknown` for its verdict. Represent uncollected smoke or health data with an empty list.
- A failed smoke check, degraded health or missed measure requires a follow-up reference, action and owner. Link existing work. The helper never creates a ticket. Use null for the follow-up when none is needed.

Exit 0 means the observation was saved. A known regression takes priority over missing data. Otherwise missing checks or an unknown verdict yield `incomplete`. Invalid records, missing briefs and duplicate IDs return exit 1. The helper checks the supplied evidence and measure text. It cannot query production or independently judge the owner's interpretation.
