import re

from flask import g, render_template, request

from .errors import Problem
from .identity import scope
from .ingest import parse, shape
from .workflow_mcp import register as register_mcp
from .workflow_tools import asset_info

DIGEST = re.compile(r"[a-f0-9]{64}")


def payload():
    if not request.is_json:
        raise Problem(415, "json_required", "Use application/json.")
    raw = request.stream.read(8193)
    if len(raw) > 8192:
        raise Problem(413, "request_too_large", "Workflow request is too large.")
    return parse(raw)


def register(app, workflows, token, credential, signal):
    base = "/api/v1/domains/<domain>/workflows"

    def control():
        value = credential()
        if request.stream.read(1):
            raise Problem(400, "invalid_workflow_input", "This workflow control takes no request body.")
        return value

    @app.get(base + "/definitions")
    def workflow_definitions(domain):
        return {"items": workflows.available(token(), domain)}

    @app.get(base + "/runs")
    def workflow_history(domain):
        return {"items": workflows.list_runs(token(), domain)}

    @app.post(base + "/runs")
    def workflow_start(domain):
        value = credential()
        body = payload()
        shape(body, ("definition", "input"))
        if not isinstance(body["definition"], str):
            raise Problem(400, "invalid_workflow_input", "A workflow definition is required.")
        return workflows.start(value, domain, body["definition"], body["input"], g.request_id), 201

    @app.get(base + "/runs/<rid>")
    def workflow_detail(domain, rid):
        return workflows.detail(token(), domain, rid)

    @app.post(base + "/runs/<rid>/advance")
    def workflow_advance(domain, rid):
        return workflows.advance(control(), domain, rid, g.request_id)

    @app.post(base + "/runs/<rid>/cancel")
    def workflow_cancel(domain, rid):
        return workflows.cancel(control(), domain, rid, g.request_id)

    @app.post(base + "/runs/<rid>/recover")
    def workflow_recover(domain, rid):
        return workflows.recover(control(), domain, rid, g.request_id)

    @app.get(base + "/proposals")
    def workflow_proposals(domain):
        return {"items": workflows.queue(token(), domain)}

    @app.get(base + "/decisions")
    def workflow_decisions(domain):
        return {"items": workflows.decision_history(token(), domain)}

    @app.get(base + "/proposals/<pid>")
    def workflow_proposal(domain, pid):
        return workflows.proposal_detail(token(), domain, pid)

    @app.post(base + "/proposals/<pid>/decision")
    def workflow_decision(domain, pid):
        value = credential()
        body = payload()
        shape(body, ("digest", "choice"))
        if (not isinstance(body["digest"], str) or not DIGEST.fullmatch(body["digest"])
                or body["choice"] not in ("approve", "reject")):
            raise Problem(400, "invalid_workflow_decision", "A valid proposal digest and decision are required.")
        result = workflows.decide(value, domain, pid, body["digest"], body["choice"], g.request_id)
        return result, {"expired": 410, "invalidated": 409}.get(result["state"], 200)

    @app.get("/domains/<domain>/workflows")
    def workflow_console(domain):
        options = workflows.available(token(), domain)
        asset = request.args.get("asset", "")
        if asset:
            with workflows.authorized(token()) as (db, account):
                asset_info(db, scope(db, account, domain, "browse"), asset)
        registry = workflows.assistant.registry
        return render_template("workflows.html", domain=domain, asset=asset, definitions=options,
                               models=[item for item in registry.models.values() if item.role == "chat"],
                               default_model=registry.default)

    @app.get("/domains/<domain>/approvals")
    def approval_centre(domain):
        with workflows.authorized(token()) as (db, account):
            scope(db, account, domain, "workflow_decide")
        return render_template("approvals.html", domain=domain)

    @app.get("/domains/<domain>/audit")
    def audit_centre(domain):
        rows = workflows.list_runs(token(), domain)
        return render_template("audit.html", domain=domain, runs=rows)

    register_mcp(app, workflows, credential, signal)
