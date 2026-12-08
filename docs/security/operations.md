# Operating and recovery design

**On integrity failure** freeze proposal decisions, record a local incident identifier and retain the affected DB, WAL and relevant checkpoint under the project ACL. Verify a consistent copy, trace the first broken sequence, then restore an independently verified backup into a new directory. Reconcile action counts and grants before re-enabling decisions. Never repair suspected evidence in place.

**On suspected disclosure** disable the affected account, revoke sessions and quarantine dependent jobs. Identify exposed source revisions using metadata-only receipts. Expire retained answers and review scoped logs. Rotate compromised local credentials. A redacted report should identify the boundary that failed and the test that prevents recurrence.

**On model failure** mark inference unavailable and retain search, graph, audit and ordinary navigation. Record the endpoint outcome, model digest and request duration. Do not start another model, change GPU settings or alter the shared service automatically.

**Restore rehearsal** create a consistent snapshot via the SQLite backup API. Record the independent audit head, schema version and fixture digests. Restore into an empty project-owned runtime directory, run foreign_key_check and integrity_check, verify the chain through the recorded head and rerun one allowed and one denied query in each domain. Require a fresh login and invalidate pre-restore sessions and pending proposals. Log the restore as a new event.
