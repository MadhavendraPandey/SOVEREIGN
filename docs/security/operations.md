# Operating and recovery design

Use `python -m sovereign migrate` during upgrade to seal the existing administrative ledger. Run `python -m sovereign security-report` against the configured database. Keep its `checkpoint` value under independent custody. Later, pass that exact value to `python -m sovereign security-report --checkpoint SEQUENCE:HASH`. A mismatch exits nonzero. The saved value can identify truncation even when the remaining rows form a valid prefix.

For a security incident, correlate the request ID in the affected response with the local `sovereign.security` log. Use the verified domain, authenticated actor, server endpoint and outcome category for triage. A local operator can read aggregate signals for every domain and the unattributed global bucket. A signed-in domain auditor with a general grant can read only that domain's daily counts at `GET /api/v1/domains/{domain}/security/events`. Daily counters are operational telemetry. The administrative and workflow ledgers provide the integrity-checked evidence.

**On integrity failure** freeze proposal decisions, record a local incident identifier and retain the affected DB, WAL and relevant checkpoint under the project ACL. Verify a consistent copy, trace the first broken sequence, then restore an independently verified backup into a new directory. Reconcile action counts and grants before re-enabling decisions. Never repair suspected evidence in place.

**On suspected disclosure** disable the affected account, revoke sessions and quarantine dependent jobs. Identify exposed source revisions using metadata-only receipts. Expire retained answers and review scoped logs. Rotate compromised local credentials. A redacted report should identify the boundary that failed and the test that prevents recurrence.

**On model failure** mark inference unavailable and retain search, graph, audit and ordinary navigation. Record the endpoint outcome, model digest and request duration. Do not start another model, change GPU settings or alter the shared service automatically.

**Restore rehearsal** create a consistent snapshot via the SQLite backup API. Record the independent audit head, schema version and fixture digests. Restore into an empty project-owned runtime directory, run foreign_key_check and integrity_check, verify the chain through the recorded head and rerun one allowed and one denied query in each domain. Require a fresh login and invalidate pre-restore sessions and pending proposals. Log the restore as a new event.
