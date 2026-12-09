# Implemented system diagrams

## 1. High-level system

```mermaid
flowchart LR
    Human["Requester, approver or auditor"] --> Browser["Local browser"]
    Browser -->|"HTTP over loopback"| App["Waitress and Flask"]
    Operator["Local operator CLI"] --> Store[("SQLite")]
    App --> Store
    App -->|"Pinned requests over loopback"| Model["Existing Ollama service"]
    App --> Views["Reports, receipts and authorized audit views"]
```

## 2. Application components

```mermaid
flowchart TD
    Browser["Jinja and same-origin JavaScript"] --> Routes["HTML, JSON and read-only MCP routes"]
    Routes --> Policy["Session and domain scope"]
    Policy --> Catalog["Catalogue, graph and document policy"]
    Policy --> AI["Assistant and scoped retrieval"]
    Policy --> Flow["Workflow engine and typed tool catalogue"]
    Policy --> Product["Search, reporting, lineage and notifications"]
    AI --> Model["Ollama adapter and model registry"]
    Flow --> Model
    Catalog --> DB[("SQLite and FTS5")]
    AI --> DB
    Flow --> DB
    Product --> DB
```

## 3. Organisational ontology

```mermaid
flowchart LR
    Domain["Organisation domain"] --> Facility["Facility"]
    Domain --> WorkOrder["Work order"]
    Facility -->|"contains"| Equipment["Equipment"]
    Document["Document"] -->|"describes"| Equipment
    Document --> Source["Versioned source"]
    Source --> Chunk["Indexed chunks"]
    WorkOrder -->|"concerns"| Equipment
```

Objects and relationships carry an organisation scope. Departments and component details can appear in source text.

## 4. Document ingestion

```mermaid
flowchart LR
    Envelope["Reviewed synthetic JSON"] --> Verify["Validate shape, import scope and references"]
    Verify --> Tx["Begin write transaction"]
    Tx --> Objects["Upsert object versions and typed edges"]
    Objects --> Sources["Write source revision and current pointer"]
    Sources --> Index["Replace current chunks"]
    Index --> Receipt["Store digest receipt and object links"]
    Receipt --> Commit["Commit with administrative audit"]
```

## 5. Permission-aware RAG

```mermaid
flowchart LR
    Question["Question plus optional asset"] --> Scope["Scope to visible current evidence"]
    Scope --> Search["Lexical and optional vector ranking"]
    Search --> Context["Bounded candidate quotations"]
    Context --> Dispatch["Recheck and send to pinned local model"]
    Dispatch --> Validate["Validate output and citation membership"]
    Validate --> Display["Recheck visibility on display"]
    Validate --> Outcome["Abstention or explicit failure"]
```

## 6. Agent execution

```mermaid
flowchart TD
    Request["Authorized operator chooses definition"] --> Run["Create owned run"]
    Run --> Claim["Claim next server-defined step"]
    Claim --> Gate["Intersect caller and agent capability"]
    Gate --> Execute["Run typed tool with server-derived agent identity"]
    Execute --> State{"Persist outcome"}
    State -->|"More steps"| Claim
    State -->|"Read result"| Complete["Completed analysis"]
    State -->|"Maintenance proposal"| Review["Pending human review"]
    State -->|"Failure"| Failed["Recorded terminal or recoverable failure"]
```

## 7. Authentication and authorization

```mermaid
sequenceDiagram
    participant B as Browser
    participant F as Flask
    participant I as Identity and scope
    participant D as SQLite
    B->>F: Login with credentials and CSRF token
    F->>I: Validate and rate-limit authentication
    I->>D: Verify password hash and create session digest
    F-->>B: HttpOnly session cookie
    B->>F: Authenticated record or action request
    F->>I: Resolve active session and requested capability
    I->>D: Intersect domain, role, compartments and object policy
    I-->>F: Scoped result or denial
    F-->>B: Authorized view or generic error
```

## 8. Human approval

```mermaid
flowchart TD
    Requester["Requester submits bounded proposal"] --> Exact["Persist exact digest, target and evidence revisions"]
    Exact --> Queue["Authorized review queue"]
    Queue --> Human["Separate approver reviews exact proposal"]
    Human --> Recheck["Recheck both actors, expiry, revisions and digest"]
    Recheck -->|"Valid approval"| Transaction["Write decision, order, relationship and audit atomically"]
    Recheck -->|"Valid rejection"| Rejected["Record rejection and audit"]
    Recheck -->|"Invalid or stale"| Denied["Deny action"]
```

## 9. Data lineage

```mermaid
flowchart LR
    Import["Versioned synthetic import receipt"] --> Object["Ontology object"]
    Object --> Revision["Recorded revision snapshots"]
    Object --> Documents["Related documents and source revisions"]
    Object --> Run["Owned workflow run"]
    Documents --> Run
    Run --> Proposal["Proposal and decision receipt"]
    Proposal --> Order["Work order and relation to equipment"]
    Proposal --> Audit["Matched workflow audit event"]
```

## 10. Audit event lifecycle

```mermaid
flowchart LR
    Action["Administrative or workflow operation"] --> Event["Canonical event with actor and correlation ID"]
    Event --> Hash["Sequence and previous hash"]
    Hash --> Commit["Transactional chain append"]
    Commit --> Verify["Verify chain against saved head"]
    Verify --> Export["Operator report or scoped application view"]
    Signal["Scoped security signal admission"] --> Counters["Daily domain and category counters"]
```

Security signal counts reflect the security-signal recording path. Run audit remains owner-scoped.

## 11. Native deployment

```mermaid
flowchart TB
    subgraph Host["Trusted Windows host"]
        Browser["Edge or compatible browser"] -->|"127.0.0.1:8765 default"| App["Project venv and Waitress"]
        Launcher["PowerShell launcher"] --> App
        Launcher --> Snapshots["Named fixture snapshots under .runtime"]
        App --> Snapshots
        App -->|"Configured literal loopback"| Ollama["Existing Ollama listener"]
        Ollama --> Store["Separately managed local model store"]
    end
```

[System overview](system-overview.md) · [Source architecture](../../ARCHITECTURE.md)
