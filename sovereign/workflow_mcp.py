import json
from dataclasses import dataclass
from typing import Callable

from flask import make_response, request

from .errors import Problem
from .ingest import parse

VERSION = "2025-06-18"


@dataclass(frozen=True)
class ReadTool:
    spec: dict
    call: Callable


def register(app, workflows, credential, signal):
    registry = {
        "list_workflows": ReadTool(
            {"name": "list_workflows", "description": "List workflows permitted for the current operator.",
             "annotations": {"readOnlyHint": True},
             "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False}},
            lambda token, domain, args: workflows.available(token, domain),
        ),
        "get_workflow_run": ReadTool(
            {"name": "get_workflow_run", "description": "Read an owned run and its authorized task history.",
             "annotations": {"readOnlyHint": True},
             "inputSchema": {"type": "object", "required": ["run_id"], "additionalProperties": False,
                             "properties": {"run_id": {"type": "string", "maxLength": 64}}}},
            lambda token, domain, args: workflows.detail(token, domain, args["run_id"]),
        ),
    }

    def response(rid, result=None, error=None, status=200):
        body = {"jsonrpc": "2.0", "id": rid}
        if error is None:
            body["result"] = result
        else:
            signal("mcp_request_denied")
            body["error"] = {"code": error[0], "message": error[1]}
        return body, status

    @app.get("/mcp/<domain>")
    def mcp_stream(domain):
        return make_response("", 405, {"Allow": "POST"})

    @app.post("/mcp/<domain>")
    def mcp(domain):
        try:
            token = credential()
            workflows.check_membership(token, domain)
        except Problem as error:
            return response(None, error=(-32001, error.message), status=error.status)
        if not request.is_json:
            return response(None, error=(-32600, "Use application/json."), status=415)
        protocol = request.headers.get("MCP-Protocol-Version")
        if protocol is not None and protocol != VERSION:
            return response(None, error=(-32600, "Unsupported protocol version."), status=400)
        accepted = request.accept_mimetypes
        if request.headers.get("Accept") and not accepted.accept_json:
            return response(None, error=(-32600, "The client must accept application/json."), status=406)
        raw = request.stream.read(8193)
        if len(raw) > 8192:
            return response(None, error=(-32600, "Request too large."), status=413)
        try:
            message = parse(raw)
        except Problem:
            return response(None, error=(-32700, "Invalid JSON."), status=400)
        if (not isinstance(message, dict) or message.keys() - {"jsonrpc", "method", "params", "id"}
                or message.get("jsonrpc") != "2.0"
                or not isinstance(message.get("method"), str)):
            return response(None, error=(-32600, "Invalid request."), status=400)
        if "id" not in message:
            return "", 202
        rid = message["id"]
        if type(rid) not in (str, int) or (isinstance(rid, str) and len(rid) > 128):
            return response(None, error=(-32600, "Invalid request ID."), status=400)
        method = message["method"]
        parameters = message.get("params", {})
        if not isinstance(parameters, dict):
            return response(rid, error=(-32602, "Invalid parameters."))
        if method == "initialize":
            return response(rid, {"protocolVersion": VERSION, "capabilities": {"tools": {}},
                                  "serverInfo": {"name": "sovereign-workflows", "version": "1.0.0"}})
        if method == "ping":
            return response(rid, {})
        if method == "tools/list":
            return response(rid, {"tools": [tool.spec for tool in registry.values()]})
        if method != "tools/call":
            return response(rid, error=(-32601, "Method unavailable."))
        name = parameters.get("name")
        args = parameters.get("arguments", {})
        tool = registry.get(name) if isinstance(name, str) else None
        valid = isinstance(args, dict) and ((name == "list_workflows" and not args) or
            (name == "get_workflow_run" and args.keys() == {"run_id"} and isinstance(args["run_id"], str)
             and 1 <= len(args["run_id"]) <= 64))
        if tool is None or not valid or parameters.keys() - {"name", "arguments", "_meta"}:
            return response(rid, error=(-32602, "Tool or arguments unavailable."))
        try:
            result = tool.call(token, domain, args)
        except Problem:
            signal("mcp_resource_unavailable")
            return response(rid, {"isError": True, "content": [{"type": "text", "text": "Resource unavailable."}]})
        return response(rid, {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]})
