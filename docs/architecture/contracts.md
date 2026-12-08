# Data and workflow contracts

## Durable records

| Record | Key and invariants |
|---|---|
| Domain, membership, grant | Domain is assigned by the authenticated route. A membership contains role capability and separately assigned visibility compartments. Disabled users and unknown scopes deny. Every account belongs to a real human operator in the intended workflow, represented by invented personas in fixtures. |
| Source, revision, chunk | Key source by (domain, source ID), revisions by stable version and content digest. Preserve immutable text, compartment and asset association. A reimport with equal identity and content is a no-op. Equal identity with different bytes is a conflict. A newer revision supersedes the old one and removes old search entries in the same transaction. |
| Object, edge | Composite (domain, ID) keys. One facility contains equipment. A document describes equipment. A work order concerns equipment. Both ends of each edge must exist in that domain. Use a type allowlist and version counter. |
| Search index and vector namespace | Bound FTS5 terms identify candidates. SQL applies current source, classification, relationship and document reader scope before application ranking. Active chunks and FTS update with source revision changes. Vectors are stored by versioned chunk and model digest. |
| Job, evidence set | Record initiating user, domain, query fingerprint, policy revision, model digest, allowed chunk IDs, bounded result and expiry. Re-authorize every dependency on read. Scope evidence to the current source revision. |
| Proposal | Store version, requester, domain, target, source revisions, canonical action arguments, expiry and SHA-256 digest of that immutable envelope. Resolve IDs on the server. An edit issues a fresh proposal and voids prior approval. |
| Work order, decision, audit | Unique work order and decision per proposal. Record distinct approver and requester, target, original evidence and request ID. Only the workflow approval transaction may write the work order. |
| Session, trace | Store a hash of each opaque session token, expiry and account. Trace spans carry timings and outcome codes. Sensitive argument or content fields stay out of telemetry. |

## Ingestion contract

A fixture envelope contains schema_version, domain, synthetic marker, principals, objects, edges, sources and an expected demonstration. The fixture bootstrap provisions memberships from trusted reviewed files only. The ordinary data importer accepts only objects, edges and sources inside an already authorized domain and rejects identity, policy and expectation fields. A bootstrap loader must explicitly project the data portion into that importer. The domain field must match the authenticated scope. Principals name roles and compartments without credentials.

Canonicalize JSON with stable key ordering and UTF-8 encoding before hashing. Reject duplicate JSON keys, duplicate IDs, oversized text, cross-domain links, unknown object types or invalid revisions. Cap each import at 2 MiB and 1,000 records. Process text as data. Import does not resolve paths, hyperlinks or embedded instructions. A rejected batch preserves the previous complete state. For relabeling, rebuild affected partitions and invalidate dependent jobs and proposals atomically with the policy change.

## Operation contracts

| Operation | Input | Result or failure |
|---|---|---|
| Browse asset | Session and domain-qualified object ID | Visible object and filtered links, or indistinguishable missing response |
| Ask | Authorized asset, question up to 512 characters | Queued job ID accessible only to its owner with continuing grants. Empty evidence yields abstention. |
| Retrieve evidence | Job, current identity and asset | Up to four (source, revision, ordinal) references with text. Citation lookup repeats authorization and checks current revision. |
| Propose | Requester confirmation, asset ID, title, evidence IDs and target version | Server-authored pending envelope valid for 15 minutes. Bad schema, unrelated evidence or inactive target rejects the request. |
| Decide | Approver session, CSRF token, proposal ID, digest and approve/reject choice | Recheck both principals, distinct identity, visible evidence, versions, expiry and digest under the write lock. Replay returns the previously committed authorized result. |
| Observe | Session and trace/job ID | Owner gets scoped job status. Domain auditor sees redacted audit events. Restricted target identifiers require the same compartment grants. |

The AI implementation admits one running request, rejects busy requests, and records answered, abstained, failed or cancelled states. Interrupted running attempts become failed after the request lease. Never replay a model-suggested mutation. Proposal transitions are pending → executed, rejected, expired, invalidated or cancelled. With BEGIN IMMEDIATE, compare the pending version, create the work order, increment target version, append audit and commit together. A crash before commit leaves the proposal pending. A crash after commit allows a retry to return the single existing order. An audit failure rolls back the write.

The verified registry uses a 2,048-token context and 224 output tokens. The request budget is 60 seconds. The process rejects concurrent inference requests without queuing. Budget system, question and evidence together. Truncate at chunk boundaries and abstain if the final template cannot fit the validated model context. Disable session-shared answer caches. The response includes source references and an explicit status. The demonstration ends at the administrative work order.
