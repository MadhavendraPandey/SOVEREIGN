import time
from datetime import UTC, datetime

from flask import make_response, redirect, render_template, request, url_for

from . import catalog, product
from .errors import Problem, missing
from .identity import scope
from .ollama import Ollama
from .workflow_defs import WORKFLOWS


def register(app, workflows, settings, registry, token, credential, form_token):
    root = "/domains/<domain>"

    @app.template_filter("utc_time")
    def utc_time(value):
        return datetime.fromtimestamp(value, UTC).strftime("%Y-%m-%d %H:%M UTC") if value is not None else "Baseline"

    @app.get("/search")
    @app.get(root + "/search")
    def global_search(domain=None):
        query = request.args.get("q", "").strip()
        if len(query) > 80:
            raise Problem(400, "invalid_parameter", "Search terms are limited to 80 characters.")
        with workflows.authorized(token()) as (db, account):
            domains = [row[0] for row in db.execute(
                "SELECT domain FROM memberships WHERE account=? ORDER BY domain", (account,))]
            if domain is not None and domain not in domains:
                raise missing()
            matches = product.search(db, workflows, account, [domain] if domain else domains, query) if query else {}
        return render_template("search.html", domain=domain, query=query, matches=matches, account=account)

    @app.get(root + "/reports")
    def reports(domain):
        asset = request.args.get("asset", "")
        with workflows.authorized(token()) as (db, account):
            access = scope(db, account, domain, "browse")
            report = product.operations_report(db, workflows, access, asset)
        download = request.args.get("download") == "1"
        content = render_template("reports.html", domain=domain, asset=asset, report=report, download=download)
        response = make_response(content)
        if download:
            response.headers["Content-Disposition"] = "attachment; filename=sovereign-operations-report.html"
        return response

    @app.get(root + "/objects/<object_id>/lineage")
    def lineage(domain, object_id):
        with workflows.authorized(token()) as (db, account):
            access = scope(db, account, domain, "browse")
            item = catalog.graph(db, access, object_id, 0)["nodes"][0]
            records = product.object_lineage(db, workflows, access, item)
        return render_template("lineage.html", domain=domain, item=item, records=records)

    @app.get(root + "/approval-records/<proposal_id>")
    def proposal_record(domain, proposal_id):
        with workflows.authorized(token()) as (db, account):
            item, event, verified = product.decision_evidence(db, workflows, account, domain, proposal_id)
        return render_template("proposal_record.html", domain=domain, item=item, event=event, verified=verified, account=account)

    @app.get(root + "/agents")
    def agents(domain):
        with workflows.authorized(token()) as (db, account):
            visible = workflows.definitions(db, account, domain)
            inventory = [(row, WORKFLOWS[row["id"]]) for row in visible]
        return render_template("agents.html", domain=domain, inventory=inventory, models=registry)

    @app.get(root + "/access")
    def access_workspace(domain):
        with workflows.authorized(token()) as (db, account):
            member = product.membership(db, account, domain)
        return render_template("access.html", domain=domain, member=member)

    @app.get(root + "/notifications")
    def notification_centre(domain):
        with workflows.authorized(token()) as (db, account):
            items = product.notifications(db, workflows, account, domain)
            signed = form_token(db)
        return render_template("notifications.html", domain=domain, items=items, csrf=signed,
                               unread=sum(not item["read"] for item in items))

    @app.post(root + "/notifications")
    def notification_update(domain):
        value = credential(request.form.get("csrf", ""))
        key = request.form.get("key", "")
        mode = request.form.get("mode")
        if not key or len(key) > 128 or mode not in {"read", "unread"}:
            raise Problem(400, "invalid_parameter", "Invalid notification selection.")
        with workflows.authorized(value, write=True) as (db, account):
            if not any(item["key"] == key for item in product.notifications(db, workflows, account, domain)):
                raise missing()
            if mode == "read":
                db.execute("INSERT OR IGNORE INTO notification_reads VALUES (?,?,?)", (account, domain, key))
            else:
                db.execute("DELETE FROM notification_reads WHERE account=? AND domain=? AND event_key=?",
                           (account, domain, key))
        return redirect(url_for("notification_centre", domain=domain), code=303)

    @app.route(root + "/models", methods=["GET", "POST"])
    def model_workspace(domain):
        value = credential(request.form.get("csrf", "")) if request.method == "POST" else token()
        with workflows.authorized(value) as (db, account):
            access = scope(db, account, domain, "browse")
            history = product.model_history(db, access)
            signed = form_token(db)
        installed = None
        if request.method == "POST":
            try:
                rows = Ollama(settings.ollama_endpoint).json("GET", "/api/tags", None, time.monotonic() + 3).get("models")
                if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
                    raise Problem(502, "invalid_model_response", "Invalid model metadata.")
                approved_tags = {model.tag for model in registry.models.values()}
                installed = {row["name"]: row for row in rows
                             if isinstance(row.get("name"), str) and row["name"] in approved_tags}
            except Problem:
                pass
            with workflows.authorized(value, write=True) as (db, account):
                scope(db, account, domain, "browse")
                previous = db.execute(
                    "SELECT available FROM model_observations WHERE domain=? AND account=? ORDER BY sequence DESC LIMIT 1",
                    (domain, account)).fetchone()
                if not previous or previous["available"] != int(installed is not None):
                    db.execute("INSERT INTO model_observations(domain,account,available,recorded_at) VALUES (?,?,?,?)",
                               (domain, account, int(installed is not None), int(time.time())))
        return render_template("models.html", domain=domain, registry=registry, installed=installed,
                               checked=request.method == "POST", history=history, csrf=signed)
