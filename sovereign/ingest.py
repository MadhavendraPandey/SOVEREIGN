import json

from .chunks import MAX_CHUNKS, replace_chunks
from .db import canonical, transaction
from .document_policy import check_document
from .errors import Problem, missing
from .identity import COMPARTMENTS, IDENTIFIER, digest, record_event, scope, session_account

KEYS = {"schema_version", "synthetic", "domain", "objects", "edges", "sources"}
OBJECT_TYPES = {"facility", "equipment", "document"}
EDGE_TYPES = {"contains": ("facility", "equipment"), "describes": ("document", "equipment")}


def invalid():
    return Problem(400, "invalid_import", "The synthetic import violates the data contract.")


def conflict():
    return Problem(409, "import_conflict", "The batch conflicts with an existing record.")


def parse(raw):
    def reject_constant(value):
        raise invalid()

    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise invalid()
        return result

    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject_constant)
    except (ValueError, RecursionError):
        raise invalid() from None


def shape(row, required, optional=()):
    if not isinstance(row, dict) or not set(required) <= row.keys() <= set(required) | set(optional):
        raise invalid()


def identifier(value):
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise invalid()


def text_field(value, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or "\x00" in value:
        raise invalid()
    try:
        value.encode("utf-8")
    except UnicodeError:
        raise invalid() from None


def allowed(value, choices):
    if not isinstance(value, str) or value not in choices:
        raise invalid()


def validate(payload, domain):
    shape(payload, KEYS)
    if type(payload["schema_version"]) is not int or payload["schema_version"] != 1:
        raise invalid()
    if payload["synthetic"] is not True or payload["domain"] != domain:
        raise invalid()
    sections = [payload[key] for key in ("objects", "edges", "sources")]
    if any(not isinstance(section, list) for section in sections):
        raise invalid()
    if not 1 <= sum(map(len, sections)) <= 1000:
        raise invalid()

    keys = []
    for row in payload["objects"]:
        shape(row, ("id", "type", "name", "compartment"))
        identifier(row["id"])
        allowed(row["type"], OBJECT_TYPES)
        text_field(row["name"], 160)
        allowed(row["compartment"], COMPARTMENTS)
        keys.append(("object", row["id"]))
    for row in payload["edges"]:
        shape(row, ("from", "type", "to"), ("compartment",))
        identifier(row["from"])
        identifier(row["to"])
        allowed(row["type"], EDGE_TYPES)
        if "compartment" in row:
            allowed(row["compartment"], COMPARTMENTS)
        keys.append(("edge", row["from"], row["type"], row["to"]))
    for row in payload["sources"]:
        shape(row, ("id", "revision", "document_id", "asset_id", "compartment", "text"))
        for key in ("id", "document_id", "asset_id"):
            identifier(row[key])
        if type(row["revision"]) is not int or not 1 <= row["revision"] <= 2_147_483_647:
            raise invalid()
        allowed(row["compartment"], COMPARTMENTS)
        text_field(row["text"], 32768)
        keys.append(("source", row["id"]))
    if len(keys) != len(set(keys)):
        raise invalid()


def permitted(compartment, groups):
    if compartment not in groups:
        raise missing()


def get_object(db, domain, identifier, groups, account):
    row = db.execute(
        "SELECT * FROM objects WHERE domain = ? AND id = ?", (domain, identifier),
    ).fetchone()
    if row is None or row["compartment"] not in groups:
        raise invalid()
    if account is not None:
        try:
            check_document(db, domain, identifier, account)
        except Problem:
            raise invalid() from None
    return row


def save_object(db, domain, row, groups, account):
    permitted(row["compartment"], groups)
    current = db.execute(
        "SELECT * FROM objects WHERE domain = ? AND id = ?", (domain, row["id"]),
    ).fetchone()
    if current is None:
        db.execute(
            "INSERT INTO objects(domain, id, type, name, compartment) VALUES (?, ?, ?, ?, ?)",
            (domain, row["id"], row["type"], row["name"], row["compartment"]),
        )
    else:
        permitted(current["compartment"], groups)
        if account is not None:
            check_document(db, domain, row["id"], account)
        if (current["type"], current["compartment"]) != (row["type"], row["compartment"]):
            raise conflict()
        if current["name"] != row["name"]:
            db.execute("UPDATE objects SET name = ?, version = version + 1 WHERE domain = ? AND id = ?",
                       (row["name"], domain, row["id"]))


def save_edge(db, domain, row, groups, account):
    left = get_object(db, domain, row["from"], groups, account)
    right = get_object(db, domain, row["to"], groups, account)
    if (left["type"], right["type"]) != EDGE_TYPES[row["type"]]:
        raise invalid()
    labels = (left["compartment"], right["compartment"])
    default = "restricted" if "restricted" in labels else "general"
    compartment = row.get("compartment", default)
    permitted(compartment, groups)
    key = (domain, row["from"], row["type"], row["to"])
    current = db.execute(
        "SELECT compartment FROM edges WHERE domain = ? AND parent = ? AND type = ? AND child = ?", key,
    ).fetchone()
    if current:
        permitted(current["compartment"], groups)
        if current["compartment"] != compartment:
            raise conflict()
    else:
        db.execute("INSERT INTO edges VALUES (?, ?, ?, ?, ?)", (*key, compartment))


def save_source(db, domain, row, groups, account):
    document = get_object(db, domain, row["document_id"], groups, account)
    asset = get_object(db, domain, row["asset_id"], groups, account)
    if (document["type"], asset["type"]) != ("document", "equipment"):
        raise invalid()
    if document["compartment"] != row["compartment"]:
        raise invalid()
    relation = db.execute(
        "SELECT compartment FROM edges WHERE domain = ? AND parent = ? AND type = 'describes' AND child = ?",
        (domain, row["document_id"], row["asset_id"]),
    ).fetchone()
    if not relation:
        raise invalid()
    permitted(relation[0], groups)
    key = (domain, row["id"])
    checksum = digest(canonical(row))
    current = db.execute(
        """SELECT s.* FROM current_sources c JOIN sources s USING(domain, id, revision)
           WHERE c.domain = ? AND c.id = ?""", key,
    ).fetchone()
    if current:
        permitted(current["compartment"], groups)
        if any(current[field] != row[field] for field in ("document_id", "asset_id", "compartment")):
            raise conflict()
        prior = db.execute("SELECT digest FROM sources WHERE domain = ? AND id = ? AND revision = ?",
                           (*key, row["revision"])).fetchone()
        if prior:
            if prior[0] != checksum:
                raise conflict()
            return
        if row["revision"] < current["revision"]:
            raise conflict()
    db.execute("INSERT INTO sources VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
               (*key, row["revision"], row["document_id"], row["asset_id"],
                row["compartment"], row["text"], checksum))
    db.execute(
        """INSERT INTO current_sources VALUES (?, ?, ?)
           ON CONFLICT(domain, id) DO UPDATE SET revision = excluded.revision""",
        (*key, row["revision"]),
    )
    replace_chunks(db, domain, row["id"], row["revision"], row["text"])


def import_records(db, domain, payload, actor, request_id, *, bootstrap=False, credential=None):
    with transaction(db, write=True):
        if credential is not None and session_account(db, credential, touch=False) != actor:
            raise Problem(401, "authentication_required", "Sign-in is required.")
        groups = COMPARTMENTS if bootstrap else scope(db, actor, domain, "import").compartments
        validate(payload, domain)
        # A domain importer may submit a partially scoped batch. Check the referenced
        # records even on replay, while keeping an exact replay free of mutations.
        checksum = digest(canonical(payload))
        key = (domain, checksum)
        replay = db.execute("SELECT 1 FROM imports WHERE domain = ? AND digest = ?", key).fetchone()
        if replay:
            db.execute("SAVEPOINT replay")
        for section, save in (("objects", save_object), ("edges", save_edge), ("sources", save_source)):
            for row in payload[section]:
                save(db, domain, row, groups, None if bootstrap else actor)
        if replay:
            db.execute("ROLLBACK TO replay")
            db.execute("RELEASE replay")
        else:
            for table, maximum in (("objects", 1000), ("edges", 5000), ("sources", 10000)):
                count = db.execute(f"SELECT count(*) FROM {table} WHERE domain = ?", (domain,)).fetchone()[0]
                if count > maximum:
                    raise invalid()
            if db.execute("SELECT count(*) FROM source_chunks").fetchone()[0] > MAX_CHUNKS:
                raise invalid()
            db.execute("INSERT INTO imports(domain, digest) VALUES (?, ?)", key)
            identifiers = {row["id"] for row in payload["objects"]}
            for row in payload["sources"]:
                identifiers.update((row["document_id"], row["asset_id"]))
            for row in payload["edges"]:
                identifiers.update((row["from"], row["to"]))
            db.executemany("INSERT INTO object_imports VALUES (?,?,?)",
                           ((domain, identifier, checksum) for identifier in sorted(identifiers)))
            record_event(db, actor, domain, "import", checksum, request_id)
    return {"digest": checksum, "replayed": bool(replay)}
