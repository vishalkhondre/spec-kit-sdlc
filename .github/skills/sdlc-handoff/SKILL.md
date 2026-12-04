---
name: sdlc-handoff
description: Prepare an advisory handoff between delivery roles for an existing Spec Kit feature without granting approval.
---

Work read-only. Ask for the feature path, current role and next decision if unclear. Use existing artifacts and cite paths and sections. Never edit evidence, impersonate a person, issue approvals or trigger deployment. A simulated role can recommend a next step only.

| Role | Read | Hand over | Human authority and limit |
| --- | --- | --- | --- |
| Product | Brief, user feedback, specification | Measurable criterion and later a UAT request for the tested digest | Owns scope and business acceptance. Cannot waive QA. |
| Architecture | Criteria, constitution, current plan | Design trade-off, constraint and verification method | Selects a design within policy. Escalates scope or policy changes. |
| Development | Approved plan, tasks, code | Diff, check results and build digest | Chooses implementation within the plan. Cannot certify independent acceptance. |
| QA | Criteria, digest, test scope and runs | Coverage, defects, retest links and QA recommendation | QA owner decides test sufficiency. Business acceptance remains separate. |
| Release | QA, UAT, candidate, target and rollback plan | Blockers and a deployment request to the named owner | Release owner authorises the target and candidate only. Readiness alone cannot deploy. |
| Operations | Deployment record, brief, health and usage | Observations, recovery recommendation and follow-up for product | Acts within the approved recovery plan. Escalates beyond it. |

Follow the requested row. For build-specific claims match the exact digest across records. On missing, stale or conflicting evidence, describe the gap and stop at the responsible human. Never infer a deployment from readiness.

Return only an advisory JSON object with these fields. Replace example values with the observed facts. Keep kind and human_decision fixed. Use null for digest before a build exists.

```json
{
  "kind": "simulation",
  "feature": "unread",
  "from": "QA",
  "to": "Product",
  "digest": "sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  "evidence": ["docs/examples/acceptance/runs.json (test_run qa-18)"],
  "recommendation": "Review the empty state after the BUG-7 retest.",
  "human_decision": "pending"
}
```

Keep this response in the conversation. A human must record any decision separately in the authorised system. Someone covering multiple roles must still respect independent review requirements.
