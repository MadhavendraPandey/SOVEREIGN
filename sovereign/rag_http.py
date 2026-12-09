import json
import time
from contextlib import nullcontext

from flask import Response, g, render_template, request, stream_with_context

from . import catalog, retrieval
from .db import connect
from .errors import Problem
from .ingest import identifier, parse, shape, text_field


def body(required, optional=()):
    if not request.is_json:
        raise Problem(415, "json_required", "Use application/json.")
    if request.content_length is not None and request.content_length > 8192:
        raise Problem(413, "request_too_large", "The AI request is too large.")
    raw = request.stream.read(8193)
    if len(raw) > 8192:
        raise Problem(413, "request_too_large", "The AI request is too large.")
    try:
        data = parse(raw)
        shape(data, required, optional)
        if data.get("anchor") is not None:
            identifier(data["anchor"])
        for key in ("question", "query"):
            if key in data:
                text_field(data[key], 512)
        if "model" in data:
            text_field(data["model"], 48)
    except Problem:
        raise Problem(400, "invalid_ai_request", "Invalid AI request parameters.") from None
    return data


def register(app, assistant, token, identity, mutation, signal):
    base = "/api/v1/domains/<domain>/ai"

    @app.get("/api/v1/ai/models")
    def models():
        with connect(assistant.database) as db:
            identity(db)
        registry = assistant.registry
        return {"models": [{"id": item.id, "role": item.role, "context": item.context}
                           for item in registry.models.values()],
                "default_chat": registry.default,
                "embedding": registry.embedding.id if registry.embedding else None}

    @app.post(base + "/index")
    def index(domain):
        credential = mutation()
        data = body((), ("anchor", "limit"))
        with assistant.authorized(credential, domain) as (db, access):
            retrieval.anchor_filter(db, access, data.get("anchor"))
        limit = data.get("limit", 8)
        if type(limit) is not int or not 1 <= limit <= 8:
            raise Problem(400, "invalid_ai_request", "Index batch limit must be between 1 and 8.")
        return assistant.index(credential, domain, data.get("anchor"), limit)

    @app.post(base + "/search")
    def search(domain):
        credential = mutation()
        data = body(("query",), ("anchor", "mode"))
        mode = data.get("mode", "hybrid")
        if mode not in ("keyword", "semantic", "hybrid"):
            raise Problem(400, "invalid_ai_request", "Unknown search mode.")
        with assistant.authorized(credential, domain) as (db, access):
            retrieval.anchor_filter(db, access, data.get("anchor"))
        with assistant.slot() if mode != "keyword" else nullcontext():
            rows, actual_mode = assistant.find(credential, domain, data.get("anchor"),
                                              data["query"], mode, time.monotonic() + 25)
        return {"mode": actual_mode, "items": [dict(retrieval.provenance(row), methods=row["methods"],
                                                    text=row["text"]) for row in rows]}

    @app.post(base + "/sessions")
    def ai_start(domain):
        credential = mutation()
        data = body((), ("anchor", "model"))
        return assistant.start(credential, domain, data.get("anchor"), data.get("model")), 201

    @app.get(base + "/sessions")
    def ai_sessions(domain):
        anchor = request.args.get("anchor")
        identifier(anchor)
        return {"items": assistant.sessions(token(), domain, anchor)}

    @app.get(base + "/sessions/<sid>")
    def ai_history(domain, sid):
        return assistant.history(token(), domain, sid)

    @app.delete(base + "/sessions/<sid>")
    def ai_close(domain, sid):
        assistant.close(mutation(), domain, sid)
        return "", 204

    @app.post(base + "/sessions/<sid>/ask")
    def ask(domain, sid):
        credential = mutation()
        data = body(("question",))
        assistant.authenticate_session(credential, domain, sid)
        request_id = g.request_id

        @stream_with_context
        def events():
            for kind, event in assistant.events(credential, domain, sid, data["question"], request_id):
                if kind == "error":
                    signal(event["code"])
                elif kind == "done" and event["outcome"] == "invalid_output":
                    signal("invalid_model_output")
                yield f"event: {kind}\ndata: {json.dumps(event, ensure_ascii=True)}\n\n"

        return Response(events(), mimetype="text/event-stream",
                        headers={"X-Accel-Buffering": "no"})

    @app.get("/domains/<domain>/assistant/<anchor>")
    def assistant_page(domain, anchor):
        with assistant.authorized(token(), domain) as (db, access):
            retrieval.anchor_filter(db, access, anchor)
            root = catalog.graph(db, access, anchor, 0)["nodes"][0]
            return render_template("assistant.html", domain=domain, anchor=anchor,
                                   subject=root,
                                   equipment_anchor=root["type"] == "equipment",
                                   models=[model for model in assistant.registry.models.values()
                                           if model.role == "chat"],
                                   default=assistant.registry.default)
