import hashlib
import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from werkzeug.security import check_password_hash, generate_password_hash

from sovereign.__main__ import load_data, load_fixture, update_account
from sovereign.config import Settings
from sovereign.db import MIGRATIONS, connect, migrate, transaction
from sovereign.document_policy import set_readers
from sovereign.http import COOKIE, create_app
from sovereign.identity import digest
from sovereign.ingest import parse
from sovereign.integrity import verify_models, verify_wheels
from sovereign.ollama import Model, Registry
from sovereign.security_audit import record_event, verify_ledger
from tests.test_rag import API, HOST, PASSWORD, Client

BASE = API + "/domains/industrial"
REPORT = BASE + "/security/events"


class SecurityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.password_hash = generate_password_hash(PASSWORD)

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name, "security.sqlite3")
        migrate(self.path)
        with connect(self.path) as db:
            for area in ("industrial", "workshop"):
                fixture = load_fixture(area)
                load_data(db, area, fixture)
                for person in fixture["principals"]:
                    update_account(db, person["id"], area, person["role"], person["compartments"], self.password_hash)
        self.app = create_app(Settings(self.path))
        self.app.testing = True

    def test_login_schema_and_atomic_credential_audit(self):
        browser = self.app.test_client()
        challenge = browser.get(API + "/auth/csrf", base_url=HOST).json["csrf"]
        signed = {"X-CSRF-Token": challenge}
        body = {"username": "IND-requester", "password": PASSWORD}
        reply = browser.post(API + "/auth/login", base_url=HOST, headers=signed, json=dict(body, label="fixture"))
        self.assertEqual(reply.status_code, 400)
        self.assertIsNone(browser.get_cookie(COOKIE, domain="127.0.0.1"))
        duplicate = json.dumps(body)[:-1] + ', "username": "IND-requester"}'
        self.assertEqual(browser.post(API + "/auth/login", base_url=HOST, headers=signed, data=duplicate,
                                      content_type="application/json").status_code, 400)
        with connect(self.path) as db:
            db.execute("""CREATE TRIGGER audit_offline BEFORE INSERT ON audit_events
                          WHEN new.action='session_opened' BEGIN SELECT RAISE(ABORT,'fixture'); END""")
            self.assertEqual(browser.post(API + "/auth/login", base_url=HOST, headers=signed, json=body).status_code, 503)
            self.assertEqual(db.execute("SELECT count(*) FROM sessions").fetchone()[0], 0)
            db.execute("DROP TRIGGER audit_offline")
        reply = browser.post(API + "/auth/login", base_url=HOST, headers=signed, json=body)
        self.assertEqual(reply.status_code, 200)
        token = browser.get_cookie(COOKIE, domain="127.0.0.1").value
        with connect(self.path) as db:
            stored = db.execute("SELECT password_hash FROM accounts WHERE id='IND-requester'").fetchone()[0]
            self.assertTrue(stored.startswith("scrypt:") and check_password_hash(stored, PASSWORD))
            self.assertEqual(db.execute("SELECT token_hash FROM sessions").fetchone()[0], digest(token))
            event = db.execute("SELECT * FROM audit_events WHERE action='session_opened'").fetchone()
            self.assertEqual((event["actor"], event["request_id"]), ("IND-requester", reply.headers["X-Request-ID"]))
            for secret in (PASSWORD, token, challenge):
                self.assertNotIn(secret, str(tuple(event)))
        csrf = browser.get(API + "/auth/session", base_url=HOST).json["csrf"]
        self.assertEqual(browser.post(API + "/auth/logout", base_url=HOST, headers={"X-CSRF-Token": csrf}).status_code, 204)
        with connect(self.path) as db:
            self.assertEqual(db.execute("SELECT action FROM audit_events ORDER BY sequence DESC LIMIT 1").fetchone()[0],
                             "session_closed")

    def test_rate_budget_across_sessions_and_routes(self):
        a, b = (Client(self.app, "IND-requester") for _ in range(2))
        peer = Client(self.app, "IND-viewer")
        payload = {"query": "registration", "mode": "keyword"}
        with patch("sovereign.identity.OPERATIONS_PER_MINUTE", 1), ThreadPoolExecutor(2) as pool:
            replies = list(pool.map(lambda c: c.request(BASE + "/ai/search", payload), (a, b)))
            self.assertEqual(sorted(reply.status_code for reply in replies), [200, 429])
            self.assertEqual(a.request("/mcp/industrial", {"method": "ping", "id": 1, "jsonrpc": "2.0"}).status_code, 429)
            self.assertEqual(peer.request(BASE + "/ai/search", payload).status_code, 200)
            with connect(self.path) as db:
                db.execute("UPDATE operation_limits SET expires=0")
            self.assertEqual(a.request(BASE + "/ai/search", payload).status_code, 200)

    def test_import_reference_visibility(self):
        with connect(self.path) as db:
            update_account(db, "IND-importer", "industrial", "importer", ["general"], self.password_hash)
        client = Client(self.app, "IND-importer")
        def reference(doc):
            return client.request(BASE + "/imports", {
                "schema_version": 1, "synthetic": True, "domain": "industrial", "objects": [], "sources": [],
                "edges": [{"from": doc, "type": "describes", "to": "IND-E1"}],
            })
        self.assertEqual(reference("IND-D1").status_code, 201)
        absent = reference("IND-D0")
        self.assertEqual(absent.status_code, 400)
        restricted = reference("IND-D2")
        self.assertEqual((restricted.status_code, restricted.json), (absent.status_code, absent.json))
        with connect(self.path) as db:
            set_readers(db, "industrial", "IND-D1", [])
        blocked = reference("IND-D1")
        self.assertEqual((blocked.status_code, blocked.json), (absent.status_code, absent.json))
        with connect(self.path) as db:
            set_readers(db, "industrial", "IND-D1", [], inherit=True)

        def end_session_before_write(raw):
            with connect(self.path) as db:
                db.execute("DELETE FROM sessions WHERE account='IND-importer'")
            return parse(raw)
        with patch("sovereign.http.parse", side_effect=end_session_before_write):
            self.assertEqual(reference("IND-D1").status_code, 401)
        with connect(self.path) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM audit_events WHERE actor='IND-importer' AND action='import'")
                             .fetchone()[0], 1)

    def test_security_report_domain_and_content_boundary(self):
        reader = Client(self.app, "IND-requester")
        auditor = Client(self.app, "IND-auditor")
        other = Client(self.app, "WK-auditor")
        with self.assertLogs("sovereign", level="INFO") as captured:
            denied = reader.request(BASE + "/sources/IND-S2/1")
            rpc = reader.request("/mcp/industrial", {"jsonrpc": "2.0", "method": "tools/call", "id": 1,
                                 "params": {"name": "list_workflows", "arguments": {"label": "FIXTURE-PRIVATE"}}})
            self.assertEqual((denied.status_code, rpc.json["error"]["code"]), (404, -32602))
            self.assertEqual(other.request(REPORT).status_code, 404)
            report = auditor.request(REPORT)
            self.assertEqual(report.status_code, 200)
            counts = {row["category"]: row["total"] for row in report.json["items"]}
            self.assertEqual(counts, {"not_found": 1, "mcp_request_denied": 1})
            self.assertEqual(reader.request(REPORT).status_code, 404)
            self.assertEqual(other.request(API + "/domains/workshop/security/events").json["items"], [])
            self.assertEqual(auditor.request(BASE + "/assets").status_code, 404)
        logs = "\n".join(captured.output)
        self.assertIn(rpc.headers["X-Request-ID"], logs)
        for private in ("IND-S2", "FIXTURE-PRIVATE", reader.csrf, PASSWORD,
                        reader.browser.get_cookie(COOKIE, domain="127.0.0.1").value):
            self.assertNotIn(private, logs + report.text)
        with connect(self.path) as db:
            update_account(db, "IND-auditor", "industrial", "auditor", ["restricted"])
        self.assertEqual(Client(self.app, "IND-auditor").request(REPORT).status_code, 404)

    def test_agent_execution_has_separate_attribution(self):
        client = Client(self.app, "IND-requester")
        base = BASE + "/workflows/runs"
        rid = client.request(base, {"definition": "inventory-availability", "input": {"asset": "IND-E1"}}).json["id"]
        self.assertEqual(client.request(base + "/" + rid + "/advance", method="POST").status_code, 200)
        audit = client.request(base + "/" + rid).json["audit"]
        self.assertTrue(audit["valid"])
        actors = {row["action"]: row["actor"] for row in audit["events"]}
        self.assertEqual(actors, {"run_started": "IND-requester", "tool_started": "IND-requester",
                                  "tool_completed": "agent:inventory-analyst"})
        with connect(self.path) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM sessions WHERE account LIKE 'agent:%'").fetchone()[0], 0)


class IntegrityTests(unittest.TestCase):
    def test_upgrade_ledger_and_verify_independent_checkpoint(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, "legacy.sqlite3")
            path.touch()
            with connect(path) as db:
                for number in (1, 2, 3):
                    db.executescript(next(MIGRATIONS.glob(f"{number:03d}_*")).read_text(encoding="utf-8"))
                db.execute("PRAGMA user_version=3")
                db.execute("""INSERT INTO audit_events(sequence,actor,action,subject,request_id)
                              VALUES (5,'local-admin','seed','WK-E1','F1')""")
            migrate(path)
            with connect(path) as db:
                old = verify_ledger(db)["checkpoint"]
                with transaction(db, write=True):
                    record_event(db, "local-admin", None, "seed", "IND-E1", "F2")
                new = verify_ledger(db, old)["checkpoint"]
            migrate(path)
            with connect(path) as db:
                self.assertEqual(verify_ledger(db, new)["sequence"], 6)
                db.execute("DELETE FROM audit_events WHERE sequence=6")
                with self.assertRaisesRegex(ValueError, "checkpoint"):
                    verify_ledger(db, new)
                db.execute("UPDATE audit_events SET subject='fixture-change' WHERE sequence=5")
                with self.assertRaisesRegex(ValueError, "sequence 5"):
                    verify_ledger(db)

    def test_offline_model_and_wheel_integrity_controls(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            layer = b"synthetic artifact"
            checksum = hashlib.sha256(layer).hexdigest()
            descriptor = {"digest": "sha256:" + checksum, "size": len(layer)}
            data = json.dumps({"schemaVersion": 2, "config": descriptor, "layers": [descriptor]}).encode()
            model = Model("test", "test:chat", hashlib.sha256(data).hexdigest(), "chat")
            registry = Registry([model], model.id)
            manifest = root / "manifests/registry.ollama.ai/library/test/chat"
            manifest.parent.mkdir(parents=True)
            manifest.write_bytes(data)
            (root / "blobs").mkdir()
            blob = root / "blobs" / ("sha256-" + checksum)
            blob.write_bytes(layer)
            self.assertEqual(verify_models(root, registry)[0]["blobs"], 2)
            blob.write_bytes(b"x" * len(layer))
            with self.assertRaisesRegex(ValueError, "blob verification"):
                verify_models(root, registry)
            manifest.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "Manifest digest"):
                verify_models(root, registry)
            lock = root / "test.lock"
            lock.write_text("flask==3.1.3 --hash=sha256:" + "0" * 64)
            (root / "flask-3.1.3-test.whl").write_bytes(b"fixture")
            with self.assertRaisesRegex(ValueError, "Wheel digest"):
                verify_wheels(root, lock)
