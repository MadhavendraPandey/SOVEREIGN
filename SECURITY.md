# Security architecture

**Trust assumption.** The operator controls a trusted Windows account on a single laptop. Users represented in the application are individually authenticated. Windows administrators, other processes running as the same OS user and an altered model service can bypass process-level guarantees. Use synthetic data throughout. The design provides application-level isolation within this boundary.

Phase 1 implements loopback Host checks, browser CSRF and session cookies, local account administration, deny-by-default browse/import scopes, and atomic membership and import audit records. Phase 4 adds a workflow-execution capability, a narrow proposal capability for requesters and a separate decision capability for approvers. [Workflow controls](docs/architecture/workflows.md) [Phase 1 evidence](docs/benchmarks/phase-1.md)

The requested Phase 3 intersects explicit document allowlists with domain membership, source and endpoint compartments, and visible graph edges. SQL filters before ranking. A short, bounded send transaction rechecks scope before server-owned evidence enters Ollama. [RAG security boundary](docs/architecture/rag.md)

## Identity and policy

Provision accounts through an interactive local bootstrap, with separate operator-supplied secrets and no credentials in fixtures. Use Werkzeug scrypt password hashing with per-password salt. Cap password input and rate-limit failed sign-ins. Return generic errors. Generate 256-bit session tokens with Python secrets, store only token digests and rotate on login or privilege change. Expire after 30 minutes idle or 8 hours absolute. Disable and revoke by server-side lookup. Local CLI administration bootstraps accounts and grants and writes an audit event atomically.

| Role | Browse and ask | Submit proposal | Decide | Read domain audit |
|---|---|---|---|---|
| Viewer | Yes | No | No | No |
| Requester | Yes | Yes | No | No |
| Approver | Yes | No | Yes, distinct from requester | No |
| Auditor | No | No | No | Daily security signal counts for a current domain membership with a general grant |
| Importer | No | No | No | No |

All permissions require an active domain membership and the target compartment. The specialist fixture represents a viewer with one additional grant. Roles never imply visibility across domains. The security report exposes aggregated, general-classification signals for an authorized domain. Workflow evidence and source revisions retain their separate visibility checks. Content import is a dedicated local administrative capability. Unknown capability, absent session, mismatched scope or unavailable policy storage denies access.

## Browser and service boundary

Bind explicitly to IPv4 loopback. Validate Host against the configured origin and port. Reject cross-origin mutations, require per-session CSRF tokens on all state changes including logout, and protect login with a pre-authentication CSRF token. Use HttpOnly, SameSite=Strict, host-only cookies, a restrictive same-origin content security policy, frame denial, escaped templates and Cache-Control: no-store on private responses. For plain loopback HTTP the prototype relies on a trusted host. Any move off-device requires TLS, Secure cookies and a revised deployment review. Disable Flask debug and external resources.

Send model traffic only to a configured, literal loopback IP and port with redirects and proxy inheritance disabled. Allow only model metadata, embedding and chat operations, fixed model digest and bounded input/output. Disallow service-management and remote model names. Verify the selected weights against the content digest once during integration. At startup validate the configured registry. Before each model call compare the installed identity and resident model state through the loopback API. Mark the adapter unavailable if the tag no longer resolves to the selected digest. Use the application's deadline and close abandoned streams. Reserve worker capacity until a cancelled upstream request has actually ended or the adapter is put offline.

## Data, actions and evidence

Use bound SQL, validated type mappings and current permissions. Give the model only authorized text, delimited as evidence, plus the user's question. Instructions embedded in documents cannot grant a new tool or alter identity. Parse output against a closed schema, verify citation membership, and escape it on display. Imported HTML is plain text. An independent approver checks the proposed change, expiry, exact asset and evidence versions. The server enforces both actors’ permissions and validates the digest and audit chain in the same transaction as the effect. [Transaction design](docs/architecture/contracts.md)

Use workspace-specific Windows ACLs for runtime database, WAL/SHM, backups and configuration. Verify effective access before first startup. Obtain secrets outside source control and store only credential hashes where feasible. Avoid raw prompts, source text, passwords, session IDs and model completions in logs. AI run history stores only checked quotations and evidence references and rechecks permissions when read. Audit fields include sequence, previous hash, UTC time, actor, domain, action, object version, policy revision, decision/reason code and correlation ID. Chain canonical records with SHA-256 and save an independent checkpoint at export. An application chain detects edits relative to a trusted checkpoint. A local administrator can rewrite both if stored together.

Schema 004 records session creation and logout with the credential change, and chains administrative and approval events. The local operator can verify a separately retained head with `python -m sovereign security-report --checkpoint SEQUENCE:HASH`. Each tool completion or failure names a server-derived `agent:` actor. The run start and tool claim identify the human. A domain auditor sees only day, category and count. The operator log adds a server-generated correlation ID, a matched endpoint, the authenticated account when available and the verified domain when present. [Controls and evidence](docs/security/phase-5.md)

Daily signal counts cover 90 UTC dates, with expired buckets removed on the next signal. The administrative ledger retains its history for verification. Segment rotation and independent checkpoint custody are operator responsibilities. AI sessions and usage records retain their existing expiry rules. [Response and recovery](docs/security/operations.md)

The browser security workspace uses the existing domain auditor policy. The execution audit retrieves only owned runs through the existing workflow API. Bundled typefaces load through a same-origin CSP font directive. [Frontend architecture](docs/architecture/frontend.md)

## Reporting

Use an existing private channel to contact the project owner. Include the commit, affected component, expected and observed behavior, and minimal synthetic evidence. Remove credentials, cookies, real data and full private logs. Coordinate disclosure with the owner before sharing a finding.
