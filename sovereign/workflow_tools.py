from dataclasses import dataclass, field
from typing import Callable

from . import catalog, retrieval
from .db import transaction
from .errors import Problem, missing
from .workflow_defs import COMPLIANCE_TERMS, EVIDENCE_QUERY


def asset_info(db, access, asset):
    row = db.execute(catalog.VISIBLE_OBJECTS + " AND o.id=? AND o.type='equipment'",
                     (*catalog.object_params(access), asset)).fetchone()
    if not row:
        raise missing()
    return dict(row)


VISIBLE_STOCK = """WITH visible AS (""" + catalog.VISIBLE_OBJECTS + """)
           SELECT {projection} FROM inventory i JOIN visible f ON f.id=i.facility JOIN visible a ON a.id=i.asset
           JOIN edges e ON e.domain=i.domain AND e.parent=i.facility AND e.child=i.asset AND e.type='contains'
           WHERE i.domain=?
             AND i.compartment IN (SELECT value FROM json_each(?))
             AND e.compartment IN (SELECT value FROM json_each(?))
"""


def stock_params(access):
    allowed = catalog.visible_ids(access)
    return (*catalog.object_params(access), access.domain, allowed, allowed)


def stock_rows(db, access, asset):
    return db.execute(
        VISIBLE_STOCK.format(projection="i.facility,i.sku,i.label,i.compartment,i.on_hand,i.required,i.version")
        + " AND i.asset=? ORDER BY i.facility,i.sku", (*stock_params(access), asset),
    ).fetchall()


def priority_stock(db, access, limit):
    return db.execute(
        VISIBLE_STOCK.format(projection="i.asset,i.sku,a.name,i.on_hand,i.required")
        + " AND i.required>i.on_hand ORDER BY i.required-i.on_hand DESC,i.asset,i.sku LIMIT ?",
        (*stock_params(access), limit),
    ).fetchall()


def inventory_availability(db, access):
    return db.execute(
        VISIBLE_STOCK.format(projection="count(*) AS lines,count(CASE WHEN i.on_hand<i.required THEN 1 END) AS shortages"),
        stock_params(access),
    ).fetchone()


def verify_dependencies(db, access, asset, references, *, fresh=True, allow_superseded=False):
    # A missing row means the result can no longer be disclosed. A change in
    # a visible row is distinguishable only when the caller already can see it.
    graph = None
    inventory = None
    changed = False
    for item in references:
        kind, *keys = item
        if kind == "object":
            name, version = keys
            row = db.execute(catalog.VISIBLE_OBJECTS + " AND o.id=?",
                             (*catalog.object_params(access), name)).fetchone()
            if not row:
                raise missing()
            changed = changed or row["version"] != version
        elif kind == "link":
            if graph is None:
                graph = {(row["from"], row["type"], row["to"])
                         for row in catalog.graph(db, access, asset, 1)["edges"]}
            if tuple(keys) not in graph:
                raise missing()
        elif kind == "source":
            source, revision, digest = keys
            try:
                row = catalog.source(db, access, source, revision)
            except Problem:
                # Earlier evidence must never be displayed against a replacement.
                if (fresh or allow_superseded) and any(
                    record["id"] == source for record in catalog.sources(db, access, asset)
                ):
                    changed = True
                    continue
                raise
            changed = changed or row["digest"] != digest
        elif kind == "inventory":
            facility, sku, version = keys
            if inventory is None:
                inventory = {(r["facility"], r["sku"]): r for r in stock_rows(db, access, asset)}
            row = inventory.get((facility, sku))
            if not row:
                raise missing()
            changed = changed or row["version"] != version
        else:
            raise stale()
    if fresh and changed:
        raise stale()


def stale():
    return Problem(409, "workflow_snapshot_changed", "A workflow input changed. Start a new run.")


@dataclass
class Context:
    db: object
    access: object
    asset: str
    prior: dict
    dependencies: list = field(default_factory=list)

    def track(self, *values):
        self.dependencies.append(list(values))


@dataclass(frozen=True)
class Tool:
    id: str
    execute: Callable
    timeout_seconds: int = 2


def asset_context(ctx):
    equipment = asset_info(ctx.db, ctx.access, ctx.asset)
    ctx.track("object", equipment["id"], equipment["version"])
    graph = catalog.graph(ctx.db, ctx.access, ctx.asset, 1)
    links = [edge for edge in graph["edges"] if edge["type"] == "contains" and edge["to"] == ctx.asset]
    linked = {edge["from"] for edge in links}
    facilities = [node for node in graph["nodes"] if node["id"] in linked]
    for row in facilities:
        ctx.track("object", row["id"], row["version"])
    for row in links:
        ctx.track("link", row["from"], row["type"], row["to"])
    return {"asset": equipment, "facilities": facilities}


def document_evidence(ctx):
    rows = retrieval.search(ctx.db, ctx.access, ctx.asset, EVIDENCE_QUERY[ctx.access.domain])
    items = []
    for row in rows:
        ctx.track("source", row["source_id"], row["revision"], row["digest"])
        items.append(dict(retrieval.provenance(row), excerpt=row["text"]))
    return {"sources": items}


def inventory_snapshot(ctx):
    rows = stock_rows(ctx.db, ctx.access, ctx.asset)
    for row in rows:
        ctx.track("inventory", row["facility"], row["sku"], row["version"])
    return {"items": [dict(row, shortage=max(0, row["required"] - row["on_hand"])) for row in rows]}


def analyze_stock(ctx):
    items = ctx.prior["inventory_snapshot"]["items"]
    shortages = [item for item in items if item["shortage"]]
    return {"status": "shortage" if shortages else "available" if items else "no_visible_stock",
            "item_count": len(items), "shortages": shortages}


def assess(ctx):
    sources = ctx.prior["document_evidence"]["sources"]
    stock = analyze_stock(ctx)
    return {"asset": ctx.asset, "status": "assessment_ready" if sources else "evidence_missing",
            "source_refs": [{"id": row["source_id"], "revision": row["revision"]} for row in sources],
            "inventory_status": stock["status"],
            "next_step": "Review the cited maintenance card and arrange authorized supplies."}


def compare_evidence(ctx):
    sources = ctx.prior["document_evidence"]["sources"]
    checks = []
    for term in COMPLIANCE_TERMS[ctx.access.domain]:
        matched = [item["source_id"] for item in sources if term in item["excerpt"].casefold()]
        checks.append({"requirement": term, "state": "evidenced" if matched else "evidence_gap",
                       "sources": list(dict.fromkeys(matched))})
    return {"status": "review_ready" if all(item["sources"] for item in checks) else "evidence_gap",
            "checks": checks}


def plan_request(ctx):
    if not ctx.prior["document_evidence"]["sources"]:
        raise Problem(422, "workflow_evidence_required", "Visible maintenance evidence is required.")
    return {"category": "inspection", "draft_origin": "template", "assessment": assess(ctx)}


def stage_proposal(ctx):
    # A pure candidate. The service writes a proposal after policy and lease checks.
    plan = ctx.prior["plan_request"]
    return {field: plan[field] for field in ("category", "draft_origin", "model", "model_digest")
            if field in plan}


def compile_report(ctx):
    return {
        "heading": "Administrative maintenance report",
        "equipment": ctx.prior["asset_context"]["asset"]["name"],
        "facilities": [row["name"] for row in ctx.prior["asset_context"]["facilities"]],
        "inventory": analyze_stock(ctx),
        "document_review": compare_evidence(ctx),
        "synthetic": True,
    }


TOOLS = {fn.__name__: Tool(fn.__name__, fn, 20 if fn is plan_request else 2)
         for fn in (asset_context, document_evidence, inventory_snapshot, analyze_stock, assess,
                    compare_evidence, plan_request, stage_proposal, compile_report)}


def seed_inventory(db, domain, records):
    with transaction(db, write=True):
        for item in records:
            if not db.execute(
                """SELECT 1 FROM edges e JOIN objects f ON e.domain=f.domain AND e.parent=f.id
                   JOIN objects a ON e.domain=a.domain AND e.child=a.id
                   WHERE e.domain=? AND e.parent=? AND e.child=? AND e.type='contains'
                   AND a.type='equipment' AND f.type='facility'""",
                (domain, item["facility"], item["asset"]),
            ).fetchone():
                raise ValueError("Synthetic inventory must reference a typed containment link.")
            db.execute(
                """INSERT INTO inventory(domain,facility,asset,sku,label,compartment,on_hand,required)
                   VALUES (?,?,?,?,?,?,?,?) ON CONFLICT DO NOTHING""",
                (domain, *(item[key] for key in ("facility", "asset", "sku", "label", "compartment",
                                                "on_hand", "required"))),
            )
