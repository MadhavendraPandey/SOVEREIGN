CREATE TABLE inventory (
    domain TEXT NOT NULL,
    facility TEXT NOT NULL,
    asset TEXT NOT NULL,
    sku TEXT NOT NULL,
    label TEXT NOT NULL,
    compartment TEXT NOT NULL CHECK (compartment IN ('general','restricted')),
    on_hand INTEGER NOT NULL CHECK (on_hand >= 0),
    required INTEGER NOT NULL CHECK (required > 0),
    version INTEGER NOT NULL DEFAULT 1 CHECK (version > 0),
    PRIMARY KEY(domain,asset,facility,sku),
    FOREIGN KEY(domain,asset) REFERENCES objects(domain,id),
    FOREIGN KEY(domain,facility) REFERENCES objects(domain,id)
) STRICT;

CREATE TABLE workflow_runs (
    id TEXT PRIMARY KEY,
    domain TEXT NOT NULL,
    owner TEXT NOT NULL REFERENCES accounts(id),
    asset TEXT NOT NULL,
    definition TEXT NOT NULL,
    config_digest TEXT NOT NULL,
    input TEXT NOT NULL,
    state TEXT NOT NULL CHECK (state IN ('ready','running','awaiting_approval','completed','failed','cancelled','rejected','expired','invalidated')),
    cursor INTEGER NOT NULL DEFAULT 0 CHECK (cursor >= 0),
    lease TEXT,
    lease_until INTEGER,
    created_at INTEGER NOT NULL,
    updated_at INTEGER NOT NULL,
    FOREIGN KEY(domain,asset) REFERENCES objects(domain,id)
) STRICT;

CREATE INDEX workflow_owner ON workflow_runs(domain,owner,created_at);
CREATE UNIQUE INDEX workflow_domain_key ON workflow_runs(domain,id);

CREATE TABLE workflow_tasks (
    run_id TEXT NOT NULL REFERENCES workflow_runs(id),
    ordinal INTEGER NOT NULL CHECK (ordinal >= 0),
    attempt INTEGER NOT NULL CHECK (attempt BETWEEN 1 AND 3),
    tool TEXT NOT NULL,
    state TEXT NOT NULL CHECK (state IN ('running','completed','failed','cancelled','interrupted')),
    started_at INTEGER NOT NULL,
    elapsed_ms INTEGER,
    outcome TEXT,
    output TEXT,
    dependencies TEXT,
    PRIMARY KEY(run_id,ordinal,attempt)
) STRICT;

CREATE TABLE workflow_proposals (
    id TEXT PRIMARY KEY,
    domain TEXT NOT NULL,
    run_id TEXT NOT NULL UNIQUE,
    payload TEXT NOT NULL,
    digest TEXT NOT NULL,
    expires_at INTEGER NOT NULL,
    state TEXT NOT NULL CHECK (state IN ('pending','executed','rejected','expired','invalidated','cancelled')),
    FOREIGN KEY(domain,run_id) REFERENCES workflow_runs(domain,id)
) STRICT;

CREATE INDEX workflow_pending ON workflow_proposals(domain,state,expires_at);

CREATE TABLE workflow_decisions (
    proposal_id TEXT PRIMARY KEY REFERENCES workflow_proposals(id),
    reviewer TEXT NOT NULL REFERENCES accounts(id),
    choice TEXT NOT NULL CHECK (choice IN ('approve','reject')),
    made_at INTEGER NOT NULL,
    request_id TEXT NOT NULL
) STRICT;

CREATE TABLE maintenance_orders (
    proposal_id TEXT PRIMARY KEY REFERENCES workflow_proposals(id),
    domain TEXT NOT NULL,
    id TEXT NOT NULL,
    asset TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('inspection','service_review')),
    UNIQUE(domain,id),
    FOREIGN KEY(domain,id) REFERENCES objects(domain,id),
    FOREIGN KEY(domain,asset) REFERENCES objects(domain,id)
) STRICT;

CREATE TABLE workflow_events (
    run_id TEXT NOT NULL REFERENCES workflow_runs(id),
    sequence INTEGER NOT NULL CHECK (sequence > 0),
    at INTEGER NOT NULL,
    actor TEXT NOT NULL,
    action TEXT NOT NULL,
    detail TEXT NOT NULL,
    request_id TEXT NOT NULL,
    previous TEXT NOT NULL,
    hash TEXT NOT NULL,
    PRIMARY KEY(run_id,sequence)
) STRICT;
