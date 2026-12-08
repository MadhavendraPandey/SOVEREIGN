import time

from .db import canonical
from .identity import digest

GENESIS = "0" * 64


def add_event(db, run_id, actor, action, detail, request_id):
    tail = db.execute(
        "SELECT sequence, hash FROM workflow_events WHERE run_id=? ORDER BY sequence DESC LIMIT 1", (run_id,),
    ).fetchone()
    sequence = tail["sequence"] + 1 if tail else 1
    previous = tail["hash"] if tail else GENESIS
    fields = (run_id, sequence, int(time.time()), actor, action, detail, request_id, previous)
    event_hash = digest(canonical(fields))
    db.execute("INSERT INTO workflow_events VALUES (?,?,?,?,?,?,?,?,?)", (*fields, event_hash))


def verified_events(db, run_id):
    events = db.execute("SELECT * FROM workflow_events WHERE run_id=? ORDER BY sequence", (run_id,)).fetchall()
    head = GENESIS
    valid = bool(events)
    for sequence, event in enumerate(events, 1):
        if event["sequence"] != sequence or event["previous"] != head:
            valid = False
        if not event["hash"] == digest(canonical(tuple(event)[:-1])):
            valid = False
        head = event["hash"]
    return {"valid": valid, "head": head, "events": [dict(event) for event in events]}
