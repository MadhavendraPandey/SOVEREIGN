ALTER TABLE audit_events ADD COLUMN previous TEXT NOT NULL DEFAULT '';
ALTER TABLE audit_events ADD COLUMN hash TEXT NOT NULL DEFAULT '';

CREATE TABLE operation_limits (
    account TEXT PRIMARY KEY REFERENCES accounts(id),
    expires INTEGER NOT NULL,
    attempts INTEGER NOT NULL
) STRICT;

CREATE TABLE security_counts (
    day TEXT NOT NULL,
    domain TEXT NOT NULL,
    category TEXT NOT NULL,
    total INTEGER NOT NULL,
    PRIMARY KEY(day, domain, category)
) STRICT;
