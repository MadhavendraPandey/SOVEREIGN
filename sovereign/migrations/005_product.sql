CREATE TABLE object_revisions (
    domain TEXT NOT NULL,
    object_id TEXT NOT NULL,
    version INTEGER NOT NULL,
    name TEXT NOT NULL,
    recorded_at INTEGER,
    PRIMARY KEY (domain,object_id,version),
    FOREIGN KEY (domain,object_id) REFERENCES objects(domain,id) ON DELETE CASCADE
) STRICT;

INSERT INTO object_revisions(domain,object_id,version,name)
SELECT domain,id,version,name FROM objects;

CREATE TRIGGER object_revision_insert AFTER INSERT ON objects BEGIN
    INSERT INTO object_revisions VALUES (new.domain,new.id,new.version,new.name,unixepoch());
END;

CREATE TRIGGER object_revision_update AFTER UPDATE OF version ON objects
WHEN new.version <> old.version BEGIN
    INSERT INTO object_revisions VALUES (new.domain,new.id,new.version,new.name,unixepoch());
END;

CREATE TABLE notification_reads (
    account TEXT NOT NULL REFERENCES accounts(id),
    domain TEXT NOT NULL REFERENCES domains(id),
    event_key TEXT NOT NULL,
    PRIMARY KEY (account,domain,event_key)
) STRICT;

CREATE TABLE object_imports (
    domain TEXT NOT NULL,
    object_id TEXT NOT NULL,
    digest TEXT NOT NULL,
    PRIMARY KEY (domain,object_id,digest),
    FOREIGN KEY (domain,object_id) REFERENCES objects(domain,id) ON DELETE CASCADE,
    FOREIGN KEY (domain,digest) REFERENCES imports(domain,digest)
) STRICT;

CREATE TABLE model_observations (
    sequence INTEGER PRIMARY KEY,
    domain TEXT NOT NULL REFERENCES domains(id),
    account TEXT NOT NULL REFERENCES accounts(id),
    available INTEGER NOT NULL CHECK (available IN (0,1)),
    recorded_at INTEGER NOT NULL
) STRICT;
CREATE INDEX model_observation_owner ON model_observations(domain,account,sequence DESC);
