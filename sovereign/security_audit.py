import hashlib
import json
import logging
import sqlite3
from datetime import UTC, datetime

from .db import canonical, connect, transaction

GENESIS = "0" * 64
FIELDS = "sequence,created_at,actor,domain,action,subject,request_id"
LOG = logging.getLogger("sovereign.security")


def fingerprint(fields, previous):
    return hashlib.sha256(canonical([*fields, previous]).encode("ascii")).hexdigest()


def seal_existing(db):
    previous = GENESIS
    for row in db.execute(f"SELECT {FIELDS} FROM audit_events ORDER BY sequence"):
        seal = fingerprint(row, previous)
        db.execute("UPDATE audit_events SET previous=?,hash=? WHERE sequence=?", (previous, seal, row[0]))
        previous = seal


def record_event(db, actor, domain, action, subject, request_id):
    if not db.in_transaction:
        raise RuntimeError("Audit events require the same transaction as their effect.")
    tail = db.execute("SELECT sequence,hash FROM audit_events ORDER BY sequence DESC LIMIT 1").fetchone()
    sequence, previous = tail if tail else (0, GENESIS)
    fields = (sequence + 1, datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S"),
              actor, domain, action, subject, request_id)
    db.execute(f"INSERT INTO audit_events({FIELDS},previous,hash) VALUES (?,?,?,?,?,?,?,?,?)",
               (*fields, previous, fingerprint(fields, previous)))


def verify_ledger(db, checkpoint=None):
    sequence, head = 0, GENESIS
    matched = checkpoint in (None, f"0:{GENESIS}")
    for row in db.execute(f"SELECT {FIELDS},previous,hash FROM audit_events ORDER BY sequence"):
        if row[0] <= sequence or row[-2] != head or row[-1] != fingerprint(tuple(row)[:-2], head):
            raise ValueError(f"Audit verification failed at sequence {row[0]}.")
        sequence = row[0]
        head = row[-1]
        if checkpoint == f"{sequence}:{head}":
            matched = True
    if not matched:
        raise ValueError("The trusted checkpoint is absent from this ledger.")
    return {"sequence": sequence, "checkpoint": f"{sequence}:{head}"}


def report_signal(database, category, endpoint, trace, token, domain):
    # All labels come from the server. Unknown or cross-domain callers count only
    # in the operator's global bucket. No resource IDs or supplied credentials are stored.
    from .identity import session_account

    event = {"event": "security", "category": category, "endpoint": endpoint, "id": trace}
    try:
        with connect(database) as db, transaction(db, write=True):
            actor = session_account(db, token, touch=False)
            member = db.execute("SELECT 1 FROM memberships WHERE account=? AND domain=?", (actor, domain)).fetchone()
            event.update(actor=actor, domain=domain if member else None)
            db.execute("DELETE FROM security_counts WHERE day < date('now','-89 days')")
            db.execute("""INSERT INTO security_counts VALUES (date('now'),?,?,1)
                          ON CONFLICT(day,domain,category) DO UPDATE SET total=total+1""",
                       (domain if member else "", category))
    except sqlite3.Error:
        LOG.warning("security_counter_unavailable id=%s", trace)
    LOG.info(json.dumps(event))


def domain_report(db, account, domain):
    from .identity import scope
    from .errors import missing

    access = scope(db, account, domain, "security_report")
    if "general" not in access.compartments:
        raise missing()
    rows = db.execute("""SELECT day,category,total FROM security_counts WHERE domain=?
                         AND day >= date('now','-89 days') ORDER BY day DESC,category""", (domain,))
    return {"domain": domain, "items": [dict(row) for row in rows]}
