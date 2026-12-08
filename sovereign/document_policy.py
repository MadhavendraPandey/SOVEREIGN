import secrets

from .db import transaction
from .errors import missing
from .identity import record_event


def check_document(db, domain, document, account):
    blocked = db.execute(
        """SELECT 1 FROM document_policies p WHERE p.domain=? AND p.document_id=?
           AND NOT EXISTS (SELECT 1 FROM document_readers r
             WHERE r.domain=p.domain AND r.document_id=p.document_id AND r.account=?)""",
        (domain, document, account),
    ).fetchone()
    if blocked:
        raise missing()


def set_readers(db, domain, document, readers, *, inherit=False):
    with transaction(db, write=True):
        if not db.execute("SELECT 1 FROM objects WHERE domain=? AND id=? AND type='document'",
                          (domain, document)).fetchone():
            raise ValueError("Document does not exist in this domain.")
        if inherit:
            db.execute("DELETE FROM document_policies WHERE domain=? AND document_id=?", (domain, document))
        else:
            for account in readers:
                if not db.execute("SELECT 1 FROM memberships WHERE domain=? AND account=?",
                                  (domain, account)).fetchone():
                    raise ValueError("All document readers must have a domain membership.")
            db.execute("INSERT OR IGNORE INTO document_policies VALUES (?,?)", (domain, document))
            db.execute("DELETE FROM document_readers WHERE domain=? AND document_id=?", (domain, document))
            db.executemany("INSERT INTO document_readers VALUES (?,?,?)",
                           ((domain, document, account) for account in sorted(set(readers))))
        record_event(db, "local-admin", domain, "document_access_set", document, secrets.token_hex(12))
