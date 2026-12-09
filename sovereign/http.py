import hmac
import json
import logging
import secrets
import sqlite3
import time
from contextlib import contextmanager

from flask import Flask, g, jsonify, make_response, redirect, render_template, request, url_for
from itsdangerous import BadSignature, URLSafeTimedSerializer
from werkzeug.exceptions import HTTPException

from . import catalog, product, product_http, rag_http, workflow_http
from .assistant import Assistant
from .config import MAX_BODY, Settings
from .db import check_schema, connect, transaction
from .errors import Problem, missing
from .identity import ROLES, admit_operation, authenticate, digest, list_domains, open_session, revoke, scope, session_account
from .ingest import import_records, parse, shape
from .ollama import Ollama, Registry
from .security_audit import domain_report, record_event, report_signal
from .workflows import Workflows

COOKIE = "sovereign_session"
LOG = logging.getLogger("sovereign.http")


def create_app(settings=None, *, registry=None, model_client=None):
    settings = settings or Settings.load()
    app = Flask(__name__)
    registry = registry or Registry.load(settings.model_registry)
    assistant = Assistant(settings.database, registry, model_client or Ollama(settings.ollama_endpoint))
    app.config.update(MAX_CONTENT_LENGTH=MAX_BODY, MAX_FORM_MEMORY_SIZE=8192)

    @app.before_request
    def boundary():
        g.request_id = secrets.token_hex(12)
        g.started = time.perf_counter()
        if request.host != settings.host:
            raise Problem(400, "invalid_host", "Invalid request host.")
        if request.method not in {"GET", "HEAD", "OPTIONS"}:
            origin = request.headers.get("Origin")
            if origin is not None and origin != settings.origin:
                raise Problem(403, "origin_denied", "Origin denied.")

    @app.after_request
    def finish(response):
        response.headers.update({
            "X-Request-ID": g.request_id,
            "Cache-Control": "no-store",
            "Content-Security-Policy": "default-src 'none'; style-src 'self'; font-src 'self'; img-src 'self'; script-src 'self'; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
            "X-Frame-Options": "DENY",
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "same-origin",
        })
        if request.endpoint not in {"health", "ready", "static"} or response.status_code >= 400:
            LOG.info(json.dumps({
                "event": "request", "id": g.request_id,
                "method": request.method if request.method in {"GET", "HEAD", "POST", "DELETE", "OPTIONS"} else "other",
                "endpoint": request.endpoint, "status": response.status_code,
                "ms": round((time.perf_counter() - g.started) * 1000, 2),
            }))
        return response

    @app.errorhandler(Problem)
    def problem(error):
        if error.status in (400, 401, 403, 404, 409, 413, 415, 422, 429) or error.code == "model_identity":
            signal(error.code)
        if request.path.startswith("/api/"):
            return jsonify(error={"code": error.code, "message": error.message}), error.status
        if request.endpoint == "login" and error.code in {
            "invalid_login", "invalid_credentials", "login_limited", "csrf_denied",
        }:
            return login_challenge(error.message, error.status)
        return render_template("error.html", message=error.message, status=error.status), error.status

    @app.errorhandler(HTTPException)
    def protocol_error(error):
        message = "The request could not be completed."
        if error.code == 404:
            message = "The requested resource is unavailable."
        return problem(Problem(error.code, "not_found" if error.code == 404 else "http_error", message))

    @app.errorhandler(sqlite3.Error)
    def storage_error(error):
        LOG.warning("storage_unavailable request_id=%s type=%s", g.request_id, type(error).__name__)
        return problem(Problem(503, "storage_unavailable", "Storage is temporarily unavailable."))

    @app.errorhandler(Exception)
    def unexpected(error):
        if app.testing:
            raise error
        LOG.error("internal_error request_id=%s type=%s", g.request_id, type(error).__name__)
        return problem(Problem(500, "internal_error", "An unexpected error occurred."))

    def token():
        return request.cookies.get(COOKIE, "")

    def signal(category):
        domain = (request.view_args or {}).get("domain")
        report_signal(settings.database, category, request.endpoint, g.request_id, token(), domain)

    def identity(db, *, touch=True):
        account = session_account(db, token(), touch=touch)
        if not account:
            raise Problem(401, "authentication_required", "Sign-in is required.")
        return account

    @contextmanager
    def read(domain):
        with connect(settings.database) as db:
            identity(db)
            with transaction(db):
                yield db, scope(db, identity(db, touch=False), domain, "browse")

    def csrf(db):
        key = db.execute("SELECT value FROM application_settings WHERE key = 'csrf_key'").fetchone()
        if key is None:
            raise sqlite3.OperationalError("Configuration unavailable")
        return URLSafeTimedSerializer(key[0], salt="sovereign-csrf-v1")

    def verify_csrf(db, audience, supplied, seconds):
        try:
            if isinstance(supplied, str) and len(supplied) <= 256:
                actual = csrf(db).loads(supplied, max_age=seconds)
                if isinstance(actual, str) and hmac.compare_digest(actual, audience):
                    return
        except BadSignature:
            pass
        raise Problem(403, "csrf_denied", "Request verification failed.")

    def json_request():
        if not request.is_json:
            raise Problem(415, "json_required", "Use application/json.")
        return request.get_data(cache=False)

    def form_token(db):
        return csrf(db).dumps("session:" + digest(token()))

    def credential(supplied=None):
        value = token()
        with connect(settings.database) as db:
            account = identity(db)
            verify_csrf(db, "session:" + digest(value),
                        request.headers.get("X-CSRF-Token") if supplied is None else supplied, 1800)
            admit_operation(db, account)
        return value

    @app.get("/healthz")
    def health():
        return {"status": "alive"}

    @app.get("/readyz")
    def ready():
        try:
            with connect(settings.database) as db:
                check_schema(db)
        except (sqlite3.Error, RuntimeError):
            return {"status": "unavailable"}, 503
        return {"status": "ready"}

    @app.get("/api/v1/auth/csrf")
    @app.get("/login")
    def login_challenge(error=None, status=200):
        with connect(settings.database) as db:
            signer = csrf(db)
            nonce = secrets.token_urlsafe(32)
            signed = signer.dumps("login:" + digest(nonce))
        if request.path == "/login":
            response = make_response(render_template("login.html", csrf=signed, error=error), status)
        else:
            response = jsonify(csrf=signed)
        response.set_cookie("sovereign_login", nonce, max_age=600, httponly=True, samesite="Strict")
        return response

    @app.post("/api/v1/auth/login")
    @app.post("/login")
    def login():
        html = request.path == "/login"
        request.max_content_length = 8192
        try:
            if html:
                form = request.form
                if any(len(form.getlist(key)) != 1 for key in form):
                    raise ValueError()
                body = form.to_dict()
                shape(body, ("username", "password", "csrf"))
            else:
                body = parse(json_request())
                shape(body, ("username", "password"))
        except (Problem, ValueError):
            raise Problem(400, "invalid_login", "Sign-in failed.") from None
        username, password = body.get("username"), body.get("password")
        if not isinstance(username, str) or not isinstance(password, str):
            raise Problem(400, "invalid_login", "Sign-in failed.")
        try:
            valid_length = len(password.encode("utf-8")) <= 256 and len(username) <= 64
        except UnicodeError:
            valid_length = False
        if not valid_length:
            raise Problem(400, "invalid_login", "Sign-in failed.")
        with connect(settings.database) as db:
            verify_csrf(db, "login:" + digest(request.cookies.get("sovereign_login", "")),
                        body.get("csrf") if html else request.headers.get("X-CSRF-Token"), 600)
            password_hash = authenticate(db, username, password)
            session = open_session(db, username, password_hash, token(), g.request_id)
        response = redirect(url_for("home"), 303) if html else jsonify(account=username)
        response.set_cookie(COOKIE, session, httponly=True, samesite="Strict")
        response.delete_cookie("sovereign_login")
        return response

    @app.get("/api/v1/auth/session")
    def session():
        with connect(settings.database) as db:
            account = identity(db)
            return {"account": account, "domains": list_domains(db, account),
                    "csrf": csrf(db).dumps("session:" + digest(token()))}

    @app.post("/api/v1/auth/logout")
    @app.post("/logout")
    def logout():
        html = request.path == "/logout"
        with connect(settings.database) as db, transaction(db, write=True):
            account = identity(db)
            verify_csrf(db, "session:" + digest(token()),
                        request.form.get("csrf") if html else request.headers.get("X-CSRF-Token"), 1800)
            revoke(db, token())
            record_event(db, account, None, "session_closed", "session", g.request_id)
        response = redirect(url_for("login_challenge"), 303) if html else make_response("", 204)
        response.delete_cookie(COOKIE)
        return response

    def integer(name, default, ceiling, minimum=0):
        value = request.args.get(name, str(default))
        if len(value) > 10 or not value.isascii() or not value.isdecimal():
            raise Problem(400, "invalid_parameter", "Invalid numeric parameter.")
        result = int(value)
        if not minimum <= result <= ceiling:
            raise Problem(400, "invalid_parameter", "Numeric parameter out of range.")
        return result

    @app.get("/")
    def home():
        if not token():
            return redirect(url_for("login_challenge"))
        with connect(settings.database) as db:
            account = session_account(db, token())
            if not account:
                return redirect(url_for("login_challenge"))
            with transaction(db):
                account = identity(db, touch=False)
                domains = list_domains(db, account)
                check_schema(db)
                summaries = [(name, product.operations_overview(db, workflows, scope(db, account, name, "browse")))
                             for name in domains]
                roles = {row["domain"]: row["role"] for row in db.execute(
                    "SELECT domain,role FROM memberships WHERE account=? ORDER BY domain", (account,))}
                audit_domains = [name for name, role in roles.items() if role == "auditor"
                                 and "general" in scope(db, account, name, "security_report").compartments]
                import_domains = [name for name, role in roles.items() if role == "importer"]
            return render_template("home.html", summaries=summaries, audit_domains=audit_domains,
                                   import_domains=import_domains, roles=roles, account=account)

    @app.get("/api/v1/domains/<domain>/assets")
    @app.get("/domains/<domain>/assets")
    def asset_list(domain):
        query = request.args.get("id", "")
        if len(query) > 64:
            raise Problem(400, "invalid_parameter", "Invalid asset ID.")
        with read(domain) as (db, access):
            result = catalog.assets(db, access, query, integer("offset", 0, 1000),
                                    integer("limit", 20, 100, 1))
        if request.path.startswith("/api/"):
            return result
        return render_template("assets.html", domain=domain, result=result, query=query)

    @app.get("/domains/<domain>/explore")
    def data_explorer(domain):
        query = request.args.get("q", "").strip()
        kind = request.args.get("type", "")
        order = request.args.get("order", "id")
        if (len(query) > 80 or kind not in {"", "document", "equipment", "facility", "work_order"}
                or order not in {"id", "name", "classification"}):
            raise Problem(400, "invalid_parameter", "Invalid catalogue filters.")
        with read(domain) as (db, access):
            listing = catalog.inventory(db, access, kind, query, order, integer("offset", 0, 1000), 20)
        return render_template("explore.html", domain=domain, listing=listing, query=query, kind=kind, order=order)

    @app.get("/api/v1/domains/<domain>/objects/<object_id>")
    @app.get("/domains/<domain>/objects/<object_id>")
    @app.get("/domains/<domain>/ontology/<object_id>", endpoint="ontology_studio")
    def object_detail(domain, object_id):
        with read(domain) as (db, access):
            result = catalog.graph(db, access, object_id, integer("depth", 2, 2))
            result["sources"] = catalog.sources(db, access, object_id)
        if request.path.startswith("/api/"):
            return result
        return render_template("object.html", domain=domain, graph=result, studio="/ontology/" in request.path,
                               assistant_enabled=bool(registry.default))

    @app.get("/api/v1/domains/<domain>/sources/<identifier>/<int:revision>")
    @app.get("/domains/<domain>/sources/<identifier>/<int:revision>")
    def source_detail(domain, identifier, revision):
        with read(domain) as (db, access):
            if not 1 <= revision <= 2_147_483_647:
                raise missing()
            result = catalog.source(db, access, identifier, revision, classification=not request.path.startswith("/api/"))
        if request.path.startswith("/api/"):
            return result
        return render_template("source.html", domain=domain, source=result)

    @app.post("/api/v1/domains/<domain>/imports")
    def import_batch(domain):
        value = credential()
        with connect(settings.database) as db:
            account = identity(db)
            scope(db, account, domain, "import")
            receipt = import_records(db, domain, parse(json_request()), account, g.request_id, credential=value)
        return receipt, 200 if receipt["replayed"] else 201

    @app.get("/domains/<domain>/imports")
    def import_centre(domain):
        with connect(settings.database) as db, transaction(db, write=True):
            scope(db, identity(db), domain, "import")
        return render_template("import.html", domain=domain)

    @app.get("/api/v1/domains/<domain>/security/events")
    def security_events(domain):
        with connect(settings.database) as db, transaction(db, write=True):
            return domain_report(db, identity(db), domain)

    @app.get("/domains/<domain>/security")
    def security_centre(domain):
        report = security_events(domain)
        evidence_path = app.root_path + "/../docs/security/phase-5-results.json"
        try:
            with open(evidence_path, encoding="utf-8") as evidence_file:
                evidence = json.load(evidence_file)
        except FileNotFoundError:
            evidence = None
        return render_template("security.html", domain=domain, report=report, evidence=evidence)

    @app.get("/domains/<domain>/system")
    def system_centre(domain):
        with read(domain) as (db, _):
            check_schema(db)
        return render_template("system.html", domain=domain, models=registry.models.values())

    @app.context_processor
    def workspace_permissions():
        domain = (request.view_args or {}).get("domain")
        if not token() or request.endpoint in {"login", "login_challenge"}:
            return {}
        try:
            with connect(settings.database) as db, transaction(db):
                account = session_account(db, token(), touch=False)
                if not account:
                    return {}
                memberships = db.execute("SELECT domain,role FROM memberships WHERE account=? ORDER BY domain",
                                         (account,)).fetchall()
                entry_points = []
                for member in memberships:
                    assigned = ROLES[member["role"]]
                    if "browse" in assigned:
                        endpoint = "data_explorer"
                    elif "import" in assigned:
                        endpoint = "import_centre"
                    elif "security_report" in assigned and "general" in scope(
                            db, account, member["domain"], "security_report").compartments:
                        endpoint = "security_centre"
                    else:
                        continue
                    entry_points.append((member["domain"], endpoint))
                shell = {"shell_account": account, "shell_csrf": form_token(db), "shell_workspaces": entry_points}
                if not domain:
                    return shell
                permissions = set()
                for capability in ("browse", "workflow_run", "workflow_decide", "security_report", "import"):
                    try:
                        access = scope(db, account, domain, capability)
                        if capability != "security_report" or "general" in access.compartments:
                            permissions.add(capability)
                    except Problem:
                        continue
                return {**shell, "permissions": permissions}
        except sqlite3.Error:
            return {}

    rag_http.register(app, assistant, token, identity, credential, signal)
    workflows = Workflows(settings.database, assistant)
    workflow_http.register(app, workflows, token, credential, signal)
    product_http.register(app, workflows, settings, registry, token, credential, form_token)
    return app
