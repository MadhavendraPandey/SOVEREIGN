CREATE TABLE document_policies (
    domain TEXT NOT NULL,
    document_id TEXT NOT NULL,
    PRIMARY KEY (domain, document_id),
    FOREIGN KEY (domain, document_id) REFERENCES objects(domain, id)
) STRICT;

CREATE TABLE document_readers (
    domain TEXT NOT NULL,
    document_id TEXT NOT NULL,
    account TEXT NOT NULL,
    PRIMARY KEY (domain, document_id, account),
    FOREIGN KEY (domain, document_id) REFERENCES document_policies(domain, document_id) ON DELETE CASCADE,
    FOREIGN KEY (domain, account) REFERENCES memberships(domain, account) ON DELETE CASCADE
) STRICT;

CREATE TABLE source_chunks (
    key INTEGER PRIMARY KEY AUTOINCREMENT,
    domain TEXT NOT NULL,
    source_id TEXT NOT NULL,
    revision INTEGER NOT NULL,
    ordinal INTEGER NOT NULL,
    text TEXT NOT NULL,
    char_start INTEGER NOT NULL,
    char_end INTEGER NOT NULL,
    UNIQUE (domain, source_id, revision, ordinal),
    FOREIGN KEY (domain, source_id, revision) REFERENCES sources(domain, id, revision)
) STRICT;

CREATE VIRTUAL TABLE chunk_terms USING fts5(text, tokenize='unicode61 remove_diacritics 2');

CREATE TRIGGER chunk_index_insert AFTER INSERT ON source_chunks BEGIN
    INSERT INTO chunk_terms(rowid, text) VALUES (new.key, new.text);
END;

CREATE TRIGGER chunk_index_delete AFTER DELETE ON source_chunks BEGIN
    DELETE FROM chunk_terms WHERE rowid = old.key;
END;

CREATE TABLE chunk_vectors (
    chunk_key INTEGER NOT NULL REFERENCES source_chunks(key) ON DELETE CASCADE,
    embedding_digest TEXT NOT NULL,
    dimensions INTEGER NOT NULL CHECK (dimensions BETWEEN 1 AND 2048),
    vector BLOB NOT NULL CHECK (length(vector) = dimensions * 4),
    PRIMARY KEY (chunk_key, embedding_digest)
) STRICT;

CREATE TABLE ai_sessions (
    id TEXT PRIMARY KEY,
    domain TEXT NOT NULL REFERENCES domains(id),
    owner TEXT NOT NULL REFERENCES accounts(id),
    anchor TEXT,
    model_id TEXT NOT NULL,
    model_digest TEXT NOT NULL,
    expires INTEGER NOT NULL,
    FOREIGN KEY (domain, anchor) REFERENCES objects(domain, id)
) STRICT;
CREATE INDEX ai_sessions_owner ON ai_sessions(owner, domain, expires);

CREATE TABLE ai_runs (
    id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES ai_sessions(id),
    created INTEGER NOT NULL,
    state TEXT NOT NULL CHECK (state IN ('running','answered','abstained','failed','cancelled')),
    outcome TEXT,
    evidence TEXT NOT NULL DEFAULT '[]',
    result TEXT,
    retrieval_ms INTEGER,
    first_token_ms INTEGER,
    generation_ms INTEGER,
    elapsed_ms INTEGER,
    prompt_tokens INTEGER,
    output_tokens INTEGER
) STRICT;
CREATE INDEX ai_runs_session ON ai_runs(session_id, created);
