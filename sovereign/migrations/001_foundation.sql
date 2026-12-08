CREATE TABLE application_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL) STRICT;

CREATE TABLE domains (id TEXT PRIMARY KEY) STRICT;

CREATE TABLE accounts (
    id TEXT PRIMARY KEY,
    password_hash TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1))
) STRICT;

CREATE TABLE memberships (
    domain TEXT NOT NULL REFERENCES domains(id),
    account TEXT NOT NULL REFERENCES accounts(id),
    role TEXT NOT NULL CHECK (role IN ('viewer', 'requester', 'approver', 'auditor', 'importer')),
    PRIMARY KEY (domain, account)
) STRICT;
CREATE INDEX memberships_account ON memberships(account, domain);

CREATE TABLE grants (
    domain TEXT NOT NULL,
    account TEXT NOT NULL,
    compartment TEXT NOT NULL CHECK (compartment IN ('general', 'restricted')),
    PRIMARY KEY (domain, account, compartment),
    FOREIGN KEY (domain, account) REFERENCES memberships(domain, account) ON DELETE CASCADE
) STRICT;

CREATE TABLE sessions (
    token_hash TEXT PRIMARY KEY,
    account TEXT NOT NULL REFERENCES accounts(id),
    issued INTEGER NOT NULL,
    last_seen INTEGER NOT NULL
) STRICT;
CREATE INDEX sessions_account ON sessions(account);

CREATE TABLE login_limits (
    bucket TEXT PRIMARY KEY,
    expires INTEGER NOT NULL,
    attempts INTEGER NOT NULL
) STRICT;

CREATE TABLE objects (
    domain TEXT NOT NULL REFERENCES domains(id),
    id TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('facility', 'equipment', 'document', 'work_order')),
    name TEXT NOT NULL,
    compartment TEXT NOT NULL CHECK (compartment IN ('general', 'restricted')),
    version INTEGER NOT NULL DEFAULT 1 CHECK (version > 0),
    PRIMARY KEY (domain, id)
) STRICT;

CREATE TABLE edges (
    domain TEXT NOT NULL,
    parent TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('contains', 'describes', 'concerns')),
    child TEXT NOT NULL,
    compartment TEXT NOT NULL CHECK (compartment IN ('general', 'restricted')),
    PRIMARY KEY (domain, parent, type, child),
    FOREIGN KEY (domain, parent) REFERENCES objects(domain, id),
    FOREIGN KEY (domain, child) REFERENCES objects(domain, id)
) STRICT;
CREATE INDEX edges_child ON edges(domain, child, parent);

CREATE TABLE sources (
    domain TEXT NOT NULL,
    id TEXT NOT NULL,
    revision INTEGER NOT NULL CHECK (revision > 0),
    document_id TEXT NOT NULL,
    asset_id TEXT NOT NULL,
    compartment TEXT NOT NULL CHECK (compartment IN ('general', 'restricted')),
    text TEXT NOT NULL,
    digest TEXT NOT NULL,
    PRIMARY KEY (domain, id, revision),
    FOREIGN KEY (domain, document_id) REFERENCES objects(domain, id),
    FOREIGN KEY (domain, asset_id) REFERENCES objects(domain, id)
) STRICT;
CREATE INDEX sources_asset ON sources(domain, asset_id, document_id);

CREATE TABLE current_sources (
    domain TEXT NOT NULL,
    id TEXT NOT NULL,
    revision INTEGER NOT NULL,
    PRIMARY KEY (domain, id),
    FOREIGN KEY (domain, id, revision) REFERENCES sources(domain, id, revision)
) STRICT;

CREATE TABLE imports (
    domain TEXT NOT NULL REFERENCES domains(id),
    digest TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (domain, digest)
) STRICT;

CREATE TABLE audit_events (
    sequence INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actor TEXT NOT NULL,
    domain TEXT REFERENCES domains(id),
    action TEXT NOT NULL,
    subject TEXT NOT NULL,
    request_id TEXT NOT NULL
) STRICT;
