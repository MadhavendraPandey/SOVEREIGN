import json
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event
from unittest.mock import patch

from werkzeug.security import generate_password_hash

from sovereign.__main__ import change_access, load_data, load_fixture, update_account
from sovereign.config import Settings
from sovereign.db import connect, migrate
from sovereign.document_policy import set_readers
from sovereign.http import COOKIE, create_app
from sovereign.ingest import KEYS, import_records
from sovereign.ollama import Registry
from sovereign.workflow_defs import WORKFLOWS
from sovereign.workflow_tools import TOOLS, Tool
from sovereign.workflows import Workflows
from tests.test_rag import CHAT, HOST, PASSWORD, Client

DOMAINS = {"industrial": "IND", "workshop": "WK"}
REQUEST = "maintenance-request"


def api(domain):
    return f"/api/v1/domains/{domain}/workflows"


class DraftAdapter:
    def __init__(self):
        self.calls = []
        self.result = {"category": "service_review"}

    def chat(self, model, messages, schema, deadline, authorize):
        with authorize():
            self.calls.append(messages)
        yield {"message": {"content": json.dumps(self.result)}, "done": True}


class WorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.password_hash = generate_password_hash(PASSWORD)

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name, "workflow.sqlite3")
        migrate(self.path)
        self.registry = Registry([CHAT], CHAT.id)
        self.drafter = DraftAdapter()
        self.app = self.application()
        with connect(self.path) as db:
            for domain in DOMAINS:
                fixture = load_fixture(domain)
                load_data(db, domain, fixture)
                for current in fixture["principals"]:
                    update_account(db, current["id"], domain, current["role"], current["compartments"],
                                   self.password_hash)
        self.requester = Client(self.app, "IND-requester")
        self.reviewer = Client(self.app, "IND-approver")

    def application(self, path=None):
        app = create_app(Settings(path or self.path), registry=self.registry, model_client=self.drafter)
        app.testing = True
        return app

    def start(self, name=REQUEST, domain="industrial", actor=None, **extra):
        actor = actor or self.requester
        response = actor.request(api(domain) + "/runs", {"definition": name,
                                 "input": {"asset": DOMAINS[domain] + "-E1", **extra}})
        self.assertEqual(response.status_code, 201, response.text)
        return response.json["id"]

    def run_to_end(self, name=REQUEST, domain="industrial", actor=None, **extra):
        actor = actor or self.requester
        rid = self.start(name, domain, actor, **extra)
        for _ in WORKFLOWS[name].steps:
            response = actor.request(api(domain) + f"/runs/{rid}/advance", method="POST")
            self.assertEqual(response.status_code, 200, response.text)
        return actor.request(api(domain) + f"/runs/{rid}").json

    def decide(self, proposal, *, who=None, domain="industrial", choice="approve", digest=None):
        who = who or self.reviewer
        return who.request(api(domain) + "/proposals/" + proposal["id"] + "/decision",
                           {"digest": digest or proposal["digest"], "choice": choice})

    def counts(self):
        with connect(self.path) as db:
            return tuple(db.execute(f"SELECT count(*) FROM {name}").fetchone()[0]
                         for name in ("workflow_proposals", "workflow_decisions", "maintenance_orders"))

    def test_product_search_and_reports_preserve_scope(self):
        outsider = Client(self.app, "WK-requester")
        specialist = Client(self.app, "IND-specialist")
        self.assertNotIn("/objects/IND-D2", self.requester.request("/search?q=IND-D2").text)
        self.assertIn("/objects/IND-D2", specialist.request("/search?q=IND-D2").text)
        self.assertNotIn("/objects/IND-E1", outsider.request("/search?q=IND-E1").text)
        report = self.requester.request("/domains/industrial/reports?asset=IND-E1&download=1")
        self.assertEqual(report.status_code, 200)
        self.assertIn("attachment;", report.headers["Content-Disposition"])
        self.assertIn("ROLLER-P04", report.text)
        self.assertNotIn("SHOP-RESERVE", report.text)
        self.assertEqual(outsider.request("/domains/industrial/reports").status_code, 404)
        with connect(self.path) as db:
            update_account(db, "IND-requester", "workshop", "viewer", ("general",))
        member = Client(self.app, "IND-requester")
        results = member.request("/search?q=E1").text
        self.assertIn("/domains/industrial/objects/IND-E1", results)
        self.assertIn("/domains/workshop/objects/WK-E1", results)

    def test_receipt_lineage_audit_and_notification_reads(self):
        run = self.run_to_end()
        pid = run["proposal"]["id"]
        centre = "/domains/industrial/notifications"
        record = "/domains/industrial/approval-records/" + pid
        self.assertIn("Approval requested", self.reviewer.request(centre).text)
        self.assertNotIn("Approval requested", self.requester.request(centre).text)
        data = {"key": "review:" + pid, "mode": "read"}
        self.assertEqual(self.reviewer.browser.post(centre, base_url=HOST, data=data).status_code, 403)
        self.assertEqual(self.reviewer.browser.post(centre, base_url=HOST, data=dict(data, csrf=self.reviewer.csrf)).status_code, 303)
        self.assertIn("0 unread", self.reviewer.request(centre).text)
        self.assertEqual(self.reviewer.browser.post(centre, base_url=HOST,
                         data=dict(data, mode="unread", csrf=self.reviewer.csrf)).status_code, 303)
        self.assertIn("1 unread", self.reviewer.request(centre).text)
        self.assertEqual(self.requester.browser.post(centre, base_url=HOST,
                         data=dict(data, csrf=self.requester.csrf)).status_code, 404)
        decided = self.decide(run["proposal"]).json
        lineage = "/domains/industrial/objects/" + decided["work_order"] + "/lineage"
        self.assertIn(record, self.reviewer.request(lineage).text)
        self.assertIn(decided["decision"]["request_id"], self.reviewer.request(record).text)
        self.assertIn("proposal executed", self.requester.request("/search?q=proposal+executed").text)
        self.assertNotIn("proposal executed</a>", self.reviewer.request("/search?q=proposal+executed").text)
        viewer = Client(self.app, "IND-viewer")
        self.assertNotIn(record, viewer.request(lineage).text)
        self.assertEqual(viewer.request(record).status_code, 404)

    def test_lineage_versions_and_workspace_roles(self):
        with connect(self.path) as db:
            db.execute("UPDATE objects SET version=version+1,name='Revised sample printer' WHERE domain='industrial' AND id='IND-E1'")
        lineage = self.requester.request("/domains/industrial/objects/IND-E1/lineage")
        self.assertIn("v1", lineage.text)
        self.assertIn("v2", lineage.text)
        self.assertIn("Dataset receipts", lineage.text)
        self.assertIn("workflow_propose".replace("_", " "), self.requester.request("/domains/industrial/access").text)
        auditor = Client(self.app, "IND-auditor")
        self.assertEqual(auditor.request("/domains/industrial/access").status_code, 200)
        self.assertEqual(auditor.request("/domains/industrial/agents").status_code, 404)
        self.assertEqual(auditor.request("/domains/industrial/models").status_code, 404)
        self.assertEqual(self.requester.request("/domains/industrial/objects/IND-D2/lineage").status_code, 404)

    def test_model_observations_are_scoped_and_only_show_registry_pins(self):
        path = "/domains/industrial/models"
        records = {"models": [{"name": CHAT.tag, "digest": CHAT.digest,
                               "details": {"quantization_level": "Q4_K_M"}}, {"name": "Unreviewed tag"}]}
        with patch("sovereign.product_http.Ollama.json", return_value=records) as inspect:
            reply = self.requester.browser.post(path, base_url=HOST, data={"csrf": self.requester.csrf})
            self.assertIn("Pinned artifact available", reply.text)
            self.assertNotIn("Unreviewed tag", reply.text)
            self.assertEqual(inspect.call_args.args[:3], ("GET", "/api/tags", None))
        self.assertIn("Model endpoint available", self.requester.request("/domains/industrial/notifications").text)
        self.assertNotIn("Model endpoint available", self.reviewer.request("/domains/industrial/notifications").text)

    def test_all_five_workflows_complete_in_both_domains(self):
        final_tasks = {"maintenance-assessment": "assess", "inventory-availability": "analyze_stock",
                       "document-compliance": "compare_evidence", REQUEST: "stage_proposal",
                       "administrative-report": "compile_report"}
        for domain, prefix in DOMAINS.items():
            owner = self.requester if prefix == "IND" else Client(self.app, "WK-requester")
            reviewer = self.reviewer if prefix == "IND" else Client(self.app, "WK-approver")
            for name, tool in final_tasks.items():
                with self.subTest(domain=domain, workflow=name):
                    before = self.counts()
                    run = self.run_to_end(name, domain, owner)
                    self.assertTrue(run["audit"]["valid"])
                    self.assertEqual(run["tasks"][-1]["tool"], tool)
                    self.assertTrue(all(task["state"] == "completed" for task in run["tasks"]))
                    self.assertTrue(all(task["elapsed_ms"] >= 0 for task in run["tasks"]))
                    self.assertNotIn("INDIGO-FABLE", json.dumps(run))
                    self.assertNotIn("PAPER-LANTERN", json.dumps(run))
                    result = run["tasks"][-1]["output"]
                    if name == REQUEST:
                        self.assertEqual(run["state"], "awaiting_approval")
                        self.assertEqual(self.counts(), (before[0] + 1, before[1], before[2]))
                        receipt = self.decide(run["proposal"], who=reviewer, domain=domain)
                        self.assertEqual(receipt.status_code, 200, receipt.text)
                        self.assertEqual(receipt.json["state"], "executed")
                        order = receipt.json["work_order"]
                        graph = owner.request(f"/api/v1/domains/{domain}/objects/{order}").json
                        self.assertIn({"from": order, "type": "concerns", "to": prefix + "-E1"}, graph["edges"])
                        self.assertEqual(self.counts(), tuple(value + 1 for value in before))
                    else:
                        self.assertEqual(run["state"], "completed")
                        self.assertEqual(self.counts(), before)
                        if name == "maintenance-assessment":
                            self.assertIn({"id": prefix + "-S1", "revision": 1}, result["source_refs"])
                        if name == "inventory-availability":
                            self.assertEqual(result["status"], "shortage")
                            self.assertEqual(result["shortages"][0]["shortage"], 1)
                        if name == "document-compliance":
                            self.assertEqual(result["status"], "review_ready")
                        if name == "administrative-report":
                            self.assertTrue(result["synthetic"])
                            self.assertEqual(result["inventory"]["status"], "shortage")

    def test_role_agent_and_domain_boundaries(self):
        viewer = Client(self.app, "IND-viewer")
        outsider = Client(self.app, "WK-requester")
        auditor = Client(self.app, "IND-auditor")
        specialist = Client(self.app, "IND-specialist")
        names = [item["id"] for item in viewer.request(api("industrial") + "/definitions").json["items"]]
        self.assertNotIn(REQUEST, names)
        self.assertEqual(auditor.request(api("industrial") + "/definitions").status_code, 404)
        for actor in (viewer, outsider, auditor, self.reviewer):
            result = actor.request(api("industrial") + "/runs",
                                   {"definition": REQUEST, "input": {"asset": "IND-E1"}})
            self.assertEqual(result.status_code, 404)
        run = self.run_to_end("inventory-availability", actor=specialist)
        self.assertNotIn("SHOP-RESERVE", json.dumps(run))
        self.assertEqual(viewer.request(api("industrial") + f"/runs/{run['id']}").status_code, 404)
        self.assertEqual(outsider.request(api("industrial") + f"/runs/{run['id']}").status_code, 404)
        self.assertEqual(auditor.request(api("industrial") + f"/runs/{run['id']}").status_code, 404)

    def test_unknown_tool_arguments_asset_and_csrf_denied(self):
        base = api("industrial")
        valid = {"definition": REQUEST, "input": {"asset": "IND-E1"}}
        self.assertEqual(self.requester.browser.post(base + "/runs", base_url=HOST, json=valid).status_code, 403)
        attempts = ((dict(valid, definition="shell"), 404),
                    (dict(valid, input={"asset": "WK-E1"}), 404),
                    (dict(valid, input={"asset": "IND-D1"}), 404),
                    (dict(valid, input={"asset": "IND-E1", "tool": "create_maintenance_work_order"}), 400),
                    (dict(valid, input={"asset": "IND-E1", "source": "WK-S1"}), 400))
        for payload, code in attempts:
            self.assertEqual(self.requester.request(base + "/runs", payload).status_code, code)
        rid = self.start()
        target = base + f"/runs/{rid}"
        self.assertEqual(self.requester.request(target + "/advance", {"tool": "shell"}).status_code, 400)
        self.assertEqual(self.requester.request(target).json["tasks"], [])
        self.assertEqual(self.counts(), (0, 0, 0))

    def test_ai_draft_is_not_an_action_and_receipt_keeps_origin(self):
        run = self.run_to_end(draft="local_ai", model=CHAT.id)
        self.assertEqual(len(self.drafter.calls), 1)
        sent = json.dumps(self.drafter.calls)
        self.assertNotIn("INDIGO-FABLE", sent)
        self.assertIn("registration check", sent)
        self.assertEqual(self.counts(), (1, 0, 0))
        response = self.decide(run["proposal"])
        self.assertEqual(response.status_code, 200)
        self.assertEqual((response.json["draft_origin"], response.json["category"]), ("local_ai", "service_review"))
        self.assertEqual(response.json["draft_model_digest"], CHAT.digest)
        self.assertEqual(self.counts(), (1, 1, 1))

    def test_invalid_model_draft_has_zero_proposals_or_effects(self):
        self.drafter.result = {"category": "inspection", "execute": True}
        rid = self.start(draft="local_ai")
        for _ in range(3):
            self.assertEqual(self.requester.request(api("industrial") + f"/runs/{rid}/advance",
                                                     method="POST").status_code, 200)
        result = self.requester.request(api("industrial") + f"/runs/{rid}/advance", method="POST")
        self.assertEqual(result.status_code, 422)
        self.assertEqual(self.counts(), (0, 0, 0))
        detail = self.requester.request(api("industrial") + f"/runs/{rid}").json
        self.assertEqual(detail["tasks"][-1]["outcome"], "invalid_action_draft")

    def test_independent_approval_and_revoked_requester(self):
        proposal = self.run_to_end()["proposal"]
        self.assertEqual(self.decide(proposal, who=self.requester).status_code, 404)
        with connect(self.path) as db:
            update_account(db, "IND-requester", "industrial", "approver", ["general"])
        same_actor = Client(self.app, "IND-requester")
        self.assertEqual(self.decide(proposal, who=same_actor).status_code, 403)
        self.assertEqual(self.decide(proposal).status_code, 404)
        self.assertEqual(self.counts(), (1, 0, 0))

    def test_digest_rejection_and_review_replay(self):
        proposal = self.run_to_end()["proposal"]
        self.assertEqual(self.decide(proposal, digest="0" * 64).status_code, 409)
        self.assertEqual(self.decide(proposal, choice="reject").json["state"], "rejected")
        self.assertEqual(self.decide(proposal, choice="reject").status_code, 200)
        self.assertEqual(self.decide(proposal).status_code, 409)
        self.assertEqual(self.counts(), (1, 1, 0))

    def test_expired_proposal_cannot_execute(self):
        proposal = self.run_to_end()["proposal"]
        with patch("sovereign.workflows.now", return_value=proposal["expires_at"] + 1):
            result = self.decide(proposal)
        self.assertEqual(result.status_code, 410)
        self.assertEqual(result.json["state"], "expired")
        self.assertEqual(self.counts(), (1, 0, 0))

    def test_stale_evidence_invalidates_visible_proposal(self):
        proposal = self.run_to_end()["proposal"]
        fixture = load_fixture("industrial")
        data = {key: fixture[key] for key in KEYS}
        data["sources"] = [dict(fixture["sources"][0], revision=2, text="Synthetic service card revised.")]
        with connect(self.path) as db:
            import_records(db, "industrial", data, "local-admin", "fixture", bootstrap=True)
        response = self.decide(proposal)
        self.assertEqual((response.status_code, response.json["state"]), (409, "invalidated"))
        self.assertEqual(self.counts(), (1, 0, 0))

    def test_stale_target_version_invalidates_visible_proposal(self):
        proposal = self.run_to_end()["proposal"]
        with connect(self.path) as db:
            db.execute("UPDATE objects SET version=version+1 WHERE domain='industrial' AND id='IND-E1'")
        response = self.decide(proposal)
        self.assertEqual((response.status_code, response.json["state"]), (409, "invalidated"))
        self.assertEqual(self.counts(), (1, 0, 0))

    def test_reviewer_document_or_domain_revocation_denies(self):
        proposal = self.run_to_end()["proposal"]
        with connect(self.path) as db:
            set_readers(db, "industrial", "IND-D1", ["IND-requester"])
            db.execute("UPDATE objects SET version=version+1 WHERE domain='industrial' AND id='IND-E1'")
        self.assertEqual(self.decide(proposal, digest="0" * 64).status_code, 404)
        self.assertEqual(self.decide(proposal).status_code, 404)
        with connect(self.path) as db:
            self.assertEqual(db.execute("SELECT state FROM workflow_proposals").fetchone()[0], "pending")
        self.assertEqual(self.reviewer.request(api("industrial") + "/proposals").json["items"], [])
        with connect(self.path) as db:
            set_readers(db, "industrial", "IND-D1", [], inherit=True)
            change_access(db, "IND-approver", "industrial")
        self.assertEqual(self.decide(proposal).status_code, 401)
        self.assertEqual(self.counts(), (1, 0, 0))

    def test_twenty_concurrent_duplicate_approvals_commit_once(self):
        reviewer_two = Client(self.app, "IND-approver")
        with ThreadPoolExecutor(max_workers=2) as pool:
            for i in range(1, 21):
                proposal = self.run_to_end()["proposal"]
                decisions = [pool.submit(self.decide, proposal, who=who)
                             for who in (self.reviewer, reviewer_two)]
                receipt_a, receipt_b = [item.result(timeout=8) for item in decisions]
                self.assertEqual((receipt_a.status_code, receipt_b.status_code), (200, 200))
                self.assertEqual(receipt_a.json["work_order"], receipt_b.json["work_order"])
                self.assertEqual(self.counts(), (i, i, i))
                replay = self.decide(proposal)
                self.assertEqual(replay.json["work_order"], receipt_a.json["work_order"])

    def test_audit_insert_failure_rolls_back_and_retry_works(self):
        proposal = self.run_to_end()["proposal"]
        with connect(self.path) as db:
            db.execute("""CREATE TRIGGER simulated_audit_failure BEFORE INSERT ON workflow_events
                 WHEN new.action='proposal_executed' BEGIN SELECT RAISE(ABORT,'test'); END""")
        self.assertEqual(self.decide(proposal).status_code, 503)
        self.assertEqual(self.counts(), (1, 0, 0))
        with connect(self.path) as db:
            self.assertEqual(db.execute("SELECT version FROM objects WHERE domain='industrial' AND id='IND-E1'").fetchone()[0], 1)
            db.execute("DROP TRIGGER simulated_audit_failure")
        self.assertEqual(self.decide(proposal).status_code, 200)
        self.assertEqual(self.counts(), (1, 1, 1))

    def test_cancellation_during_step_blocks_commit(self):
        rid = self.start("maintenance-assessment")
        actor_two = Client(self.app, "IND-requester")
        began, finish = Event(), Event()
        original = TOOLS["asset_context"]

        def paused(context):
            began.set()
            if not finish.wait(3):
                self.fail("cancellation did not reach the engine")
            return original.execute(context)

        path = api("industrial") + f"/runs/{rid}"
        with patch.dict(TOOLS, {"asset_context": Tool("asset_context", paused, 5)}), ThreadPoolExecutor() as pool:
            pending = pool.submit(actor_two.request, path + "/advance", method="POST")
            self.assertTrue(began.wait(3))
            try:
                self.assertEqual(self.requester.request(path + "/cancel", method="POST").json["state"], "cancelled")
            finally:
                finish.set()
            self.assertEqual(pending.result(timeout=8).status_code, 409)
        result = self.requester.request(path).json
        self.assertEqual(result["state"], "cancelled")
        self.assertIsNone(result["tasks"][0]["output"])

    def test_timeout_recovery_and_restart_lease_resume(self):
        rid = self.start("inventory-availability")
        path = api("industrial") + f"/runs/{rid}"
        real = TOOLS["asset_context"]
        with patch.dict(TOOLS, {"asset_context": Tool("asset_context", real.execute, 0)}):
            self.assertEqual(self.requester.request(path + "/advance", method="POST").status_code, 504)
        self.assertEqual(self.requester.request(path + "/recover", method="POST").json["state"], "ready")
        token = self.requester.browser.get_cookie(COOKIE, domain="127.0.0.1").value
        Workflows(self.path, None).claim(token, "industrial", rid, "test-crash")
        started = self.requester.request(path).json
        self.assertEqual(started["state"], "running")
        restarted = Client(self.application(), "IND-requester")
        self.assertEqual(restarted.request(path + "/recover", method="POST").status_code, 409)
        with patch("sovereign.workflows.now", return_value=started["lease_until"] + 1):
            self.assertEqual(restarted.request(path + "/recover", method="POST").json["state"], "ready")
        for _ in WORKFLOWS["inventory-availability"].steps:
            self.assertEqual(restarted.request(path + "/advance", method="POST").status_code, 200)
        done = restarted.request(path).json
        self.assertEqual(done["state"], "completed")
        self.assertEqual([task["state"] for task in done["tasks"][:3]], ["failed", "interrupted", "completed"])

    def test_backup_reopen_and_detect_middle_edit(self):
        run = self.run_to_end()
        receipt = self.decide(run["proposal"]).json
        path = api("industrial") + f"/runs/{run['id']}"
        checkpoint = self.requester.request(path).json["audit"]["head"]
        copy = self.path.with_name("backup.sqlite3")
        target = sqlite3.connect(copy)
        try:
            with connect(self.path) as source:
                source.backup(target)
        finally:
            target.close()
        other = Client(self.application(copy), "IND-requester")
        restored = other.request(path).json
        self.assertEqual(restored["audit"]["head"], checkpoint)
        self.assertTrue(restored["audit"]["valid"])
        with connect(copy) as db:
            event = db.execute(
                "SELECT request_id FROM audit_events WHERE action='maintenance_proposal_executed'").fetchone()[0]
            self.assertEqual(event, receipt["decision"]["request_id"])
            db.execute("UPDATE workflow_events SET detail='changed' WHERE run_id=? AND sequence=2", (run["id"],))
        self.assertFalse(other.request(path).json["audit"]["valid"])

    def test_mcp_read_only_and_owner_scoped(self):
        run = self.run_to_end("administrative-report")
        path = "/mcp/industrial"

        def rpc(client, method, params=None, request_id=True):
            body = {"jsonrpc": "2.0", "method": method, "params": params or {}}
            if request_id:
                body["id"] = 1
            return client.browser.post(path, base_url=HOST, json=body,
                       headers={"X-CSRF-Token": client.csrf, "MCP-Protocol-Version": "2025-06-18",
                                "Accept": "application/json, text/event-stream"})

        self.assertEqual(rpc(self.requester, "initialize").json["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual(rpc(self.requester, "notifications/initialized", request_id=False).status_code, 202)
        tools = rpc(self.requester, "tools/list").json["result"]["tools"]
        self.assertEqual({tool["name"] for tool in tools}, {"list_workflows", "get_workflow_run"})
        args = {"name": "get_workflow_run", "arguments": {"run_id": run["id"]}}
        reply = rpc(self.requester, "tools/call", args).json["result"]
        self.assertEqual(json.loads(reply["content"][0]["text"])["id"], run["id"])
        self.assertTrue(rpc(self.reviewer, "tools/call", args).json["result"]["isError"])
        self.assertEqual(rpc(self.requester, "tools/call", {"name": "create_maintenance_work_order"})
                         .json["error"]["code"], -32602)
        self.assertEqual(self.requester.browser.get(path, base_url=HOST).status_code, 405)
        page = self.requester.request("/domains/industrial/workflows?asset=IND-E1")
        self.assertEqual(page.status_code, 200)
        self.assertIn("workflows.js", page.text)
