import json

from .errors import Problem, missing


def visible_ids(access):
    # Binding JSON as one parameter avoids both generated SQL and variable limits.
    return json.dumps(access.compartments)


VISIBLE_OBJECTS = """
    SELECT o.id, o.type, o.name, o.compartment, o.version FROM objects o
    WHERE o.domain = ? AND o.compartment IN (SELECT value FROM json_each(?))
      AND NOT EXISTS (SELECT 1 FROM document_policies p
        WHERE p.domain=o.domain AND p.document_id=o.id AND NOT EXISTS (
          SELECT 1 FROM document_readers r
          WHERE r.domain=p.domain AND r.document_id=p.document_id AND r.account=?))
"""


def object_params(access):
    return access.domain, visible_ids(access), access.account


def assets(db, access, asset_id, offset, limit):
    predicate = " WHERE type = 'equipment' AND (? = '' OR id = ?)"
    parameters = (*object_params(access), asset_id, asset_id)
    scoped = "WITH visible AS (" + VISIBLE_OBJECTS + ") "
    count = db.execute(scoped + "SELECT count(*) FROM visible" + predicate, parameters).fetchone()[0]
    rows = db.execute(
        scoped + "SELECT * FROM visible" + predicate + " ORDER BY id LIMIT ? OFFSET ?",
        (*parameters, limit, offset),
    )
    return {"items": [dict(row) for row in rows], "total": count, "offset": offset, "limit": limit}


def inventory(db, access, kind, query, order, offset, limit):
    sort = {"id": "id", "name": "name COLLATE NOCASE", "classification": "compartment"}[order]
    scoped = "WITH visible AS (" + VISIBLE_OBJECTS + ") "
    groups = [dict(row) for row in db.execute(
        scoped + "SELECT type, count(*) AS total FROM visible GROUP BY type ORDER BY type", object_params(access))]
    predicate = """ WHERE (?='' OR type=?) AND
                    (instr(lower(id),lower(?))>0 OR instr(lower(name),lower(?))>0)"""
    params = (*object_params(access), kind, kind, query, query)
    total = db.execute(scoped + "SELECT count(*) FROM visible" + predicate, params).fetchone()[0]
    rows = db.execute(scoped + "SELECT * FROM visible" + predicate + f" ORDER BY {sort}, id LIMIT ? OFFSET ?",
                      (*params, limit, offset))
    items = [dict(row) for row in rows]
    for item in items:
        if item["type"] == "document":
            item["sources"] = sources(db, access, item["id"])
    return {"items": items, "groups": groups, "total": total, "offset": offset, "limit": limit}


def graph(db, access, root, depth):
    if not 0 <= depth <= 2:
        raise Problem(400, "invalid_depth", "Graph depth must be between 0 and 2.")
    groups = visible_ids(access)
    node = db.execute(VISIBLE_OBJECTS + " AND id = ?", (*object_params(access), root)).fetchone()
    if not node:
        raise missing()
    nodes = {root: dict(node)}
    edges = {}
    frontier = [root]
    for _ in range(depth):
        if not frontier:
            break
        next_ids = set()
        rows = db.execute(
            """WITH visible AS (""" + VISIBLE_OBJECTS + """),
               frontier AS (SELECT value FROM json_each(?))
               SELECT e.parent, e.type, e.child
               FROM edges e JOIN visible a ON a.id = e.parent JOIN visible b ON b.id = e.child
               WHERE e.domain = ? AND e.compartment IN (SELECT value FROM json_each(?))
                 AND (e.parent IN frontier OR e.child IN frontier)
               ORDER BY e.parent, e.type, e.child""",
            (*object_params(access), json.dumps(frontier), access.domain, groups),
        )
        for row in rows:
            edge = tuple(row)
            edges[edge] = {"from": edge[0], "type": edge[1], "to": edge[2]}
            next_ids.update((edge[0], edge[2]))
        frontier = sorted(next_ids - nodes.keys())
        rows = db.execute(
            VISIBLE_OBJECTS + " AND id IN (SELECT value FROM json_each(?)) ORDER BY id",
            (*object_params(access), json.dumps(frontier)),
        )
        nodes.update((row["id"], dict(row)) for row in rows)
    return {"root": root, "nodes": list(nodes.values()), "edges": list(edges.values())}


VISIBLE_SOURCES = """
    WITH visible AS (""" + VISIBLE_OBJECTS + """)
    {projection}
    FROM current_sources c JOIN sources s USING(domain, id, revision)
    JOIN visible doc ON doc.id = s.document_id JOIN visible asset ON asset.id = s.asset_id
    JOIN edges e ON e.domain = s.domain AND e.parent = s.document_id
      AND e.child = s.asset_id AND e.type = 'describes'
    WHERE c.domain = ?
      AND s.compartment IN (SELECT value FROM json_each(?))
      AND e.compartment IN (SELECT value FROM json_each(?))
"""


SOURCE_METADATA = "SELECT s.id, s.revision, s.digest, s.document_id, s.asset_id, doc.name AS title"


def source_params(access):
    groups = visible_ids(access)
    return *object_params(access), access.domain, groups, groups


def sources(db, access, object_id):
    rows = db.execute(VISIBLE_SOURCES.format(projection=SOURCE_METADATA) +
                      " AND (s.asset_id = ? OR s.document_id = ?) ORDER BY s.id",
                      (*source_params(access), object_id, object_id))
    return [dict(row) for row in rows]


def source(db, access, identifier, revision, *, classification=False):
    projection = SOURCE_METADATA + ", s.text"
    if classification:
        projection += ", s.compartment"
    row = db.execute(
        VISIBLE_SOURCES.format(projection=projection) +
        " AND s.id = ? AND s.revision = ?",
        (*source_params(access), identifier, revision),
    ).fetchone()
    if row is None:
        raise missing()
    return dict(row)
