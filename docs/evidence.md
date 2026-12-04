# QA evidence, version 1

The release candidate supplies its feature ID and immutable digest. Compare them with an independently obtained QA record. This is the [quickstart](quickstart.md) record. Its fictional run, `demo-01`, has no connection to the failed test in the [acceptance walkthrough](acceptance.md).

```json
{
  "version": 1,
  "feature": "unread",
  "digest": "sha256:dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd",
  "test_run": "demo-01",
  "decision": "approved"
}
```

Use integer version 1 and nonempty strings with no surrounding whitespace. The digest is lowercase SHA-256 with 64 hexadecimal digits. The only decisions are approved and rejected. Duplicate, missing and extra fields are invalid.

Save the example as qa.json in a scratch directory. Run the following from that directory using the installed script or its source equivalent.

```bash
python /path/to/extension/scripts/verify.py --feature unread --digest sha256:dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd --evidence qa.json
```

Exit 0 means a matching approval. Exit 1 means a mismatch or unusable evidence. Exit 2 means incorrect arguments. Read the JSON reason for detail. A changed digest needs a new test decision even when the commit is unchanged.

A fabricated record can match. The caller must obtain both inputs from trusted systems. This helper checks consistency only. It neither authenticates the issuer nor deploys a build.

For criterion-level results and a separate human decision, see [functional QA and UAT](acceptance.md).
