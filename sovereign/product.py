"""Scoped projections for connected product workspaces."""

from datetime import UTC, datetime

from . import catalog, retrieval
from .assistant import run_evidence_visible
from .errors import Problem, missing
from .identity import ROLES, scope
from .workflow_audit import verified_events
from .workflow_tools import (Context, asset_info, compare_evidence, document_evidence,
                             inventory_availability, priority_stock, stock_rows)


def membership(db, account, domain):
    row = db.execute("SELECT role FROM memberships WHERE account=? AND domain=?", (account, domain)).fetchone()
    if row is None:
        raise missing()
    role = row["role"]
    permissions = sorted(ROLES[role])
    access = scope(db, account, domain, permissions[0])
    return {"account": account, "role": role, "permissions": permissions, "compartments": access.compartments}


def runs(db, workflows, account, domain, asset=None, *, active=False):
    rows = db.execute(
        """SELECT id FROM workflow_runs WHERE owner=? AND domain=? AND (? IS NULL OR asset=?)
             AND (NOT ? OR state IN ('ready','running','awaiting_approval'))
           ORDER BY updated_at DESC,rowid DESC LIMIT 40""", (account, domain, asset, asset, active)).fetchall()
    visible = []
    for row in rows:
        try:
            visible.append(workflows.run_detail(db, account, domain, row["id"]))
        except Problem:
            continue
    return visible


def search(db, workflows, account, domains, query):
    matches = {}
    term = query.casefold()

    def add(group, label, detail, endpoint, **params):
        hits = matches.setdefault(group, [])
        if len(hits) < 24:
            hits.append(dict(label=label, detail=detail, endpoint=endpoint, params=params))

    for domain in domains:
        rights = membership(db, account, domain)["permissions"]
        if "browse" in rights:
            access = scope(db, account, domain, "browse")
            result = catalog.inventory(db, access, "", query, "id", 0, 24)
            groups = {"equipment": "Equipment", "facility": "Facilities", "document": "Documents",
                      "work_order": "Work orders"}
            for item in result["items"]:
                add(groups[item["type"]], item["name"], item["id"], "object_detail", domain=domain, object_id=item["id"])
            visible = catalog.VISIBLE_SOURCES.format(projection=catalog.SOURCE_METADATA)
            for row in db.execute(visible + " AND instr(lower(s.id),lower(?))>0 ORDER BY s.id LIMIT 24",
                                  (*catalog.source_params(access), query)):
                add("Sources", row["title"], f"{row['id']} · revision {row['revision']}",
                    "source_detail", domain=domain, identifier=row["id"], revision=row["revision"])
            evidence = retrieval.search(db, access, None, query, limit=6)
            for row in {(item["source_id"], item["revision"]): item for item in evidence}.values():
                add("Document evidence", row["title"], f"{row['source_id']} · revision {row['revision']}",
                    "source_detail", domain=domain, identifier=row["source_id"], revision=row["revision"])
        if "workflow_run" in rights:
            for spec in workflows.definitions(db, account, domain):
                if term in f"{spec['title']} {spec['id']} {spec['agent']}".casefold():
                    add("Workflow definitions", spec["title"], spec["agent"], "workflow_console",
                        domain=domain, definition=spec["id"])
            for run in runs(db, workflows, account, domain):
                if term in f"{run['id']} {run['definition']} {run['asset']} {run['state']}".casefold():
                    add("Workflow runs", run["definition"], run["state"], "workflow_console", domain=domain, run=run["id"])
                for event in run["audit"]["events"]:
                    if term.replace("_", " ") in f"{event['action']} {event['request_id']} {event['actor']}".replace("_", " ").casefold():
                        add("Execution audit", event["action"].replace("_", " "), event["request_id"], "audit_centre",
                            domain=domain, run=run["id"], event=event["sequence"])
    return matches


def order_proposal(db, workflows, account, domain, object_id):
    order = db.execute("SELECT proposal_id FROM maintenance_orders WHERE domain=? AND id=?",
                       (domain, object_id)).fetchone()
    if order:
        try:
            row, _ = workflows.visible_proposal(db, account, domain, order["proposal_id"])
        except Problem:
            return None
        return row["id"]
    return None


def object_lineage(db, workflows, access, root):
    domain, account, identifier = access.domain, access.account, root["id"]
    revisions = db.execute(
        "SELECT version,name,recorded_at FROM object_revisions WHERE domain=? AND object_id=? ORDER BY version DESC",
        (domain, identifier)).fetchall()
    receipts = db.execute(
        """SELECT i.digest,i.created_at FROM object_imports o JOIN imports i USING(domain,digest)
           WHERE o.domain=? AND o.object_id=? ORDER BY i.created_at DESC,i.digest LIMIT 40""",
        (domain, identifier)).fetchall()
    source_versions = []
    for source in catalog.sources(db, access, identifier):
        source_versions.extend(db.execute(
            "SELECT id,revision,digest FROM sources WHERE domain=? AND id=? ORDER BY revision DESC LIMIT 30",
            (domain, source["id"])).fetchall())
    return {"revisions": revisions, "receipts": receipts, "sources": source_versions,
            "runs": runs(db, workflows, account, domain, identifier) if root["type"] == "equipment" else [],
            "proposal": order_proposal(db, workflows, account, domain, identifier)}


def decision_evidence(db, workflows, account, domain, proposal_id):
    row, payload = workflows.visible_proposal(db, account, domain, proposal_id)
    proposal = workflows.described_proposal(db, row, payload)
    decision = proposal["decision"]
    audit = verified_events(db, row["run_id"])
    event = next((item for item in audit["events"] if decision and item["request_id"] == decision["request_id"]
                  and item["action"] in {"proposal_executed", "proposal_rejected"}), None)
    return proposal, event, audit["valid"]


def operations_report(db, workflows, access, selected):
    account, domain = access.account, access.domain
    equipment = [dict(row) for row in db.execute(
        catalog.VISIBLE_OBJECTS + " AND o.type='equipment' ORDER BY o.id", catalog.object_params(access))]
    if selected:
        equipment = [asset_info(db, access, selected)]
    holdings = []
    evidence = []
    excerpts = []
    for asset in equipment:
        stock = [dict(row, asset=asset["id"]) for row in stock_rows(db, access, asset["id"])
                 if row["on_hand"] < row["required"]]
        holdings.extend(stock)
        sources = catalog.sources(db, access, asset["id"])
        if selected:
            context = Context(db, access, selected, {})
            context.prior["document_evidence"] = document_evidence(context)
            asset["checklist"] = compare_evidence(context)["checks"]
            excerpts.extend(context.prior["document_evidence"]["sources"])
        evidence.extend(sources)
    activity = runs(db, workflows, account, domain, selected or None)
    decisions = []
    if "workflow_decide" in membership(db, account, domain)["permissions"]:
        decisions = [item for item in workflows.reviewed_proposals(db, account, domain)
                     if not selected or item["asset"] == selected]
    return {"equipment": equipment, "shortages": holdings, "sources": evidence, "excerpts": excerpts, "runs": activity,
            "decisions": decisions,
            "completed": sum(item["state"] == "completed" for item in activity),
            "generated": datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC"), "author": account}


def dashboard_excerpts(db, access, query, excluded=()):
    seen = {}
    for row in retrieval.search(db, access, None, query, limit=6):
        seen.setdefault((row["source_id"], row["revision"]), row)
    distinct = [row for key, row in seen.items() if key not in excluded]
    return (distinct or list(seen.values()))[:2]


def operations_dashboard(db, workflows, access):
    account, domain = access.account, access.domain
    active = runs(db, workflows, account, domain, active=True)
    events = notifications(db, workflows, account, domain)
    sources = db.execute(
        catalog.VISIBLE_SOURCES.format(projection=catalog.SOURCE_METADATA) + " ORDER BY s.revision DESC,s.id LIMIT 4",
        catalog.source_params(access),
    ).fetchall()
    maintenance = dashboard_excerpts(db, access, "inspection due requires maintenance")
    condition = dashboard_excerpts(db, access, "condition airflow humidity wear fault",
                                   {(row["source_id"], row["revision"]) for row in maintenance})
    return {
        "inventory": inventory_availability(db, access), "stock": priority_stock(db, access, 5),
        "condition": condition, "maintenance": maintenance,
        "sources": sources, "active": active, "recent": events[:5],
        "reviews": [event for event in events if event["title"] == "Approval requested"],
    }


def notifications(db, workflows, account, domain):
    rights = membership(db, account, domain)["permissions"]
    read = {row[0] for row in db.execute("SELECT event_key FROM notification_reads WHERE account=? AND domain=?",
                                        (account, domain))}
    events = []

    def add(key, title, detail, at, endpoint, **params):
        events.append(dict(key=key, title=title, detail=detail, at=at, endpoint=endpoint, params=params, read=key in read))

    if "workflow_run" in rights:
        for run in runs(db, workflows, account, domain):
            if run["state"] in {"completed", "failed"}:
                add(f"run:{run['id']}:{run['state']}", "Workflow " + run["state"], run["definition"],
                    run["updated_at"], "workflow_console", domain=domain, run=run["id"])
            if run["proposal"]:
                item = run["proposal"]
                add(f"request:{item['id']}:{item['state']}", "Maintenance request " + item["state"],
                    run["asset"], run["updated_at"], "proposal_record", domain=domain, proposal_id=item["id"])
            for task in run["tasks"]:
                output = task["output"] or {}
                if task["tool"] == "analyze_stock" and output.get("status") == "shortage":
                    add(f"shortage:{run['id']}:{task['attempt']}", "Inventory shortage", run["asset"],
                        task["started_at"], "workflow_console", domain=domain, run=run["id"])
    if "workflow_decide" in rights:
        for item in workflows.pending_proposals(db, account, domain):
            started = db.execute("SELECT updated_at FROM workflow_runs WHERE id=?", (item["run"],)).fetchone()[0]
            add(f"review:{item['proposal_id']}", "Approval requested", item["asset"], started,
                "proposal_record", domain=domain, proposal_id=item["proposal_id"])
    if "browse" in rights:
        for observation in db.execute(
            "SELECT * FROM model_observations WHERE account=? AND domain=? ORDER BY sequence DESC LIMIT 10",
            (account, domain)):
            add(f"model:{observation['sequence']}", "Model endpoint available" if observation["available"]
                else "Model endpoint unavailable", "Local service observation", observation["recorded_at"],
                "model_workspace", domain=domain)
    return sorted(events, key=lambda event: (event["at"], event["key"]), reverse=True)


def model_history(db, access):
    visible = "WITH visible AS (" + catalog.VISIBLE_OBJECTS + ") "
    rows = db.execute(
        visible + """SELECT s.model_id,s.model_digest,s.anchor,r.evidence,r.elapsed_ms,r.output_tokens
           FROM ai_sessions s JOIN ai_runs r ON r.session_id=s.id
           WHERE s.owner=? AND s.domain=? AND s.expires>unixepoch()
             AND (s.anchor IS NULL OR s.anchor IN (SELECT id FROM visible))
           ORDER BY r.created DESC,r.rowid DESC LIMIT 100""",
        (*catalog.object_params(access), access.account, access.domain)).fetchall()
    grouped = {}
    for row in rows:
        if run_evidence_visible(db, access, row["anchor"], row["evidence"]):
            grouped.setdefault((row["model_id"], row["model_digest"]), []).append(row)
    result = []
    for (model_id, model_digest), entries in grouped.items():
        elapsed = [row["elapsed_ms"] for row in entries if row["elapsed_ms"] is not None]
        tokens = [row["output_tokens"] for row in entries if row["output_tokens"] is not None]
        result.append(dict(model_id=model_id, model_digest=model_digest, runs=len(entries),
                           mean_ms=round(sum(elapsed) / len(elapsed)) if elapsed else None,
                           tokens=sum(tokens) if tokens else None))
    return result
