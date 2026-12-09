import copy
import re
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

from sovereign.__main__ import change_access, load_fixture, update_account
from sovereign.config import Settings
from sovereign.db import connect, migrate
from sovereign.http import COOKIE, create_app
from sovereign.ingest import KEYS
from sovereign.workflow_tools import seed_inventory

HOST = "http://127.0.0.1:8765"
PASSWORD = "synthetic fixture test password"
API = "/api/v1"
CASES = [(domain, load_fixture(domain)) for domain in ("industrial", "workshop")]


class RouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.password_hash = generate_password_hash(PASSWORD)

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.settings = Settings(Path(temp.name, "app.sqlite3"))
        migrate(self.settings.database)
        self.app = create_app(self.settings)
        self.app.testing = True
        self.client = self.app.test_client()
        with connect(self.settings.database) as db:
            for domain, fixture in CASES:
                for person in fixture["principals"]:
                    update_account(db, person["id"], domain, person["role"],
                                   person["compartments"], self.password_hash)
                update_account(db, domain + "-importer", domain, "importer",
                               ("general", "restricted"), self.password_hash)
        for domain, fixture in CASES:
            self.login(domain + "-importer")
            receipt = self.send_import(domain, self.payload(fixture))
            self.assertEqual(receipt.status_code, 201)

    @staticmethod
    def payload(fixture):
        return copy.deepcopy({k: fixture[k] for k in KEYS})

    def request(self, path, **kwargs):
        return self.client.open(path, base_url=HOST, **kwargs)

    def login(self, user):
        challenge = self.request(API + "/auth/csrf").json["csrf"]
        result = self.request(API + "/auth/login", method="POST",
                              json={"username": user, "password": PASSWORD},
                              headers={"X-CSRF-Token": challenge})
        self.assertEqual(result.status_code, 200, result.data)
        return result

    def csrf(self):
        return self.request(API + "/auth/session").json["csrf"]

    def send_import(self, domain, payload):
        return self.request(f"{API}/domains/{domain}/imports", method="POST", json=payload,
                            headers={"X-CSRF-Token": self.csrf()})

    def counts(self, db, domain):
        return tuple(db.execute(f"SELECT count(*) FROM {table} WHERE domain = ?", (domain,)).fetchone()[0]
                     for table in ("objects", "edges", "current_sources", "sources", "imports"))

    def test_replay_and_durable_receipts_in_both_domains(self):
        for domain, fixture in CASES:
            with self.subTest(domain=domain):
                self.login(domain + "-importer")
                response = self.send_import(domain, self.payload(fixture))
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.json["replayed"])
                with connect(self.settings.database) as db:
                    self.assertEqual(self.counts(db, domain), (4, 3, 2, 2, 1))
                    event = db.execute("SELECT subject FROM audit_events WHERE domain = ? AND action = 'import'",
                                       (domain,)).fetchall()
                    self.assertEqual([x[0] for x in event], [response.json["digest"]])

    def test_invalid_edge_rolls_back_prior_object_change(self):
        for domain, fixture in CASES:
            self.login(domain + "-importer")
            bad = self.payload(fixture)
            bad["objects"][0]["name"] = "Must be rolled back"
            bad["edges"][0]["to"] = "MISSING"
            self.assertEqual(self.send_import(domain, bad).status_code, 400)
            with connect(self.settings.database) as db:
                self.assertEqual(self.counts(db, domain), (4, 3, 2, 2, 1))
                self.assertEqual(db.execute("SELECT name FROM objects WHERE domain = ? AND id = ?",
                                            (domain, fixture["objects"][0]["id"])).fetchone()[0],
                                 fixture["objects"][0]["name"])

    def test_audit_failure_rolls_back_import(self):
        domain, fixture = CASES[0]
        self.login(domain + "-importer")
        with connect(self.settings.database) as db:
            db.execute("""CREATE TRIGGER refuse_audit BEFORE INSERT ON audit_events
                          BEGIN SELECT RAISE(ABORT, 'test audit unavailable'); END""")
        changed = self.payload(fixture)
        changed["objects"][0]["name"] = "Rolled back with audit"
        self.assertEqual(self.send_import(domain, changed).status_code, 503)
        with connect(self.settings.database) as db:
            self.assertEqual(self.counts(db, domain), (4, 3, 2, 2, 1))
            self.assertEqual(db.execute("SELECT version FROM objects WHERE domain = ? AND id = ?",
                                        (domain, changed["objects"][0]["id"])).fetchone()[0], 1)

    def test_revision_conflict_and_current_pointer(self):
        for domain, fixture in CASES:
            self.login(domain + "-importer")
            payload = self.payload(fixture)
            general = payload["sources"][0]
            general["text"] = "Synthetic replacement at revision two."
            self.assertEqual(self.send_import(domain, payload).status_code, 409)
            general["revision"] = 2
            self.assertEqual(self.send_import(domain, payload).status_code, 201)
            self.assertEqual(self.send_import(domain, self.payload(fixture)).status_code, 200)
            self.login(fixture["expected"]["actor"])
            base = f"{API}/domains/{domain}/sources/{general['id']}"
            self.assertEqual(self.request(base + "/1").status_code, 404)
            self.assertEqual(self.request(base + "/2").json["text"], general["text"])
            with connect(self.settings.database) as db:
                self.assertEqual(self.counts(db, domain), (4, 3, 2, 3, 2))
                pointers = dict(db.execute("SELECT id, revision FROM current_sources WHERE domain = ?", (domain,)))
                self.assertEqual(pointers, {general["id"]: 2, payload["sources"][1]["id"]: 1})

    def test_direction_and_cross_domain_rules(self):
        domain, fixture = CASES[0]
        self.login(domain + "-importer")
        ids = {row["type"]: row["id"] for row in fixture["objects"]}
        for edge_type, expected in {"contains": ("facility", "equipment"),
                                    "describes": ("document", "equipment")}.items():
            for left, left_id in ids.items():
                for right, right_id in ids.items():
                    if (left, right) == expected:
                        continue
                    with self.subTest(edge_type=edge_type, left=left, right=right):
                        bad = self.payload(fixture)
                        bad["edges"] = [{"from": left_id, "type": edge_type, "to": right_id}]
                        self.assertEqual(self.send_import(domain, bad).status_code, 400)
        bad = self.payload(fixture)
        bad["edges"][0]["to"] = CASES[1][1]["objects"][1]["id"]
        self.assertEqual(self.send_import(domain, bad).status_code, 400)
        bad = self.payload(fixture)
        bad["domain"] = CASES[1][0]
        self.assertEqual(self.send_import(domain, bad).status_code, 400)

    def test_import_parser_schema_guards(self):
        domain, fixture = CASES[0]
        self.login(domain + "-importer")
        path = f"{API}/domains/{domain}/imports"
        headers = {"X-CSRF-Token": self.csrf()}
        self.assertEqual(self.request(path, method="POST", headers=headers, json=fixture).status_code, 400)
        for raw, code, kind in ((b'{"id":1,"id":2}', 400, "application/json"),
                                (b"x" * (2 * 1024 * 1024 + 1), 413, "application/json"),
                                (b'{}', 415, "text/plain")):
            self.assertEqual(self.request(path, method="POST", headers=headers, data=raw,
                                          content_type=kind).status_code, code)

    def test_graph_visibility_and_sources_for_both_users(self):
        for domain, fixture in CASES:
            root = fixture["expected"]["proposed_action"]["target"]
            graph = f"{API}/domains/{domain}/objects/{root}"
            self.login(fixture["expected"]["actor"])
            limited = self.request(graph).json
            self.assertEqual(len(limited["nodes"]), 3)
            self.assertEqual(len(limited["edges"]), 2)
            self.assertEqual([s["id"] for s in limited["sources"]], [fixture["expected"]["visible_source"]])
            hidden = self.request(f"{API}/domains/{domain}/sources/{fixture['expected']['hidden_source']}/1")
            unknown = self.request(f"{API}/domains/{domain}/sources/UNKNOWN/1")
            self.assertEqual((hidden.status_code, hidden.data), (unknown.status_code, unknown.data))
            self.login(fixture["principals"][-1]["id"])
            full = self.request(graph).json
            self.assertEqual(len(full["nodes"]), 4)
            self.assertEqual(len(full["edges"]), 3)
            self.assertEqual(len(full["sources"]), 2)
            self.assertEqual(self.request(graph + "?depth=3").status_code, 400)
            self.assertEqual(len(self.request(graph + "?depth=0").json["nodes"]), 1)

    def test_two_hop_traversal_deduplicates_and_filters_edges(self):
        domain, fixture = CASES[0]
        root = fixture["objects"][1]["id"]
        self.login(domain + "-importer")
        payload = self.payload(fixture)
        doc3 = {"id": "NEW-D3", "type": "document", "name": "General part card", "compartment": "general"}
        assets = [{"id": "NEW-E2", "type": "equipment", "name": "Label alignment tool", "compartment": "general"},
                  {"id": "NEW-E3", "type": "equipment", "name": "Restricted store asset", "compartment": "restricted"}]
        payload["objects"].extend([doc3, *assets])
        for document in (fixture["objects"][2]["id"], doc3["id"]):
            payload["edges"].append({"from": document, "type": "describes", "to": "NEW-E2"})
        payload["edges"].extend([
            {"from": doc3["id"], "type": "describes", "to": root},
            {"from": doc3["id"], "type": "describes", "to": "NEW-E3"},
            {"from": fixture["objects"][0]["id"], "type": "contains", "to": root, "compartment": "restricted"},
        ])
        self.assertEqual(self.send_import(domain, payload).status_code, 400)  # Duplicate edge key.
        payload["edges"].pop(0)
        self.assertEqual(self.send_import(domain, payload).status_code, 409)  # Immutable edge label.
        payload["edges"].pop()
        payload["edges"].append({"from": fixture["objects"][0]["id"], "type": "contains",
                                  "to": "NEW-E2", "compartment": "restricted"})
        self.assertEqual(self.send_import(domain, payload).status_code, 201)
        self.login(fixture["expected"]["actor"])
        path = f"{API}/domains/{domain}"
        graph = self.request(path + f"/objects/{root}?depth=2").json
        keys = [n["id"] for n in graph["nodes"]]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertIn("NEW-E2", keys)
        self.assertNotIn("NEW-E3", keys)
        self.assertNotIn({"from": fixture["objects"][0]["id"], "type": "contains", "to": "NEW-E2"},
                         graph["edges"])
        first = self.request(path + "/assets?limit=1").json
        second = self.request(path + "/assets?limit=1&offset=1").json
        self.assertEqual(first["total"], 2)
        self.assertNotEqual(first["items"][0]["id"], second["items"][0]["id"])
        self.assertEqual(self.request(path + "/assets?id=NEW-E3").json["total"], 0)

    def test_phase_one_role_matrix_and_domain_separation(self):
        for domain, fixture in CASES:
            path = f"{API}/domains/{domain}"
            sibling = next(name for name, _ in CASES if name != domain)
            users = [(p["id"], p["role"]) for p in fixture["principals"]]
            users.append((domain + "-importer", "importer"))
            for username, role in users:
                with self.subTest(user=username):
                    self.login(username)
                    self.assertEqual(self.request(path + "/assets").status_code,
                                     404 if role in ("auditor", "importer") else 200)
                    self.assertEqual(self.send_import(domain, self.payload(fixture)).status_code,
                                     200 if role == "importer" else 404)
                    self.assertEqual(self.request(f"{API}/domains/{sibling}/assets").status_code, 404)

    def test_role_change_revocation_and_disabled_account(self):
        domain, fixture = CASES[0]
        user = fixture["expected"]["actor"]
        path = f"{API}/domains/{domain}/assets"
        self.login(user)
        self.assertEqual(self.request(path).status_code, 200)
        with connect(self.settings.database) as db:
            update_account(db, user, domain, "auditor", ("general",))
        self.assertEqual(self.request(path).status_code, 401)
        self.login(user)
        self.assertEqual(self.request(path).status_code, 404)
        with connect(self.settings.database) as db:
            change_access(db, user, domain)
        self.assertEqual(self.request(path).status_code, 401)
        self.login(user)
        self.assertEqual(self.request(path).status_code, 404)
        with connect(self.settings.database) as db:
            change_access(db, user, None)
        self.assertEqual(self.request(path).status_code, 401)
        csrf = self.request(API + "/auth/csrf").json["csrf"]
        self.assertEqual(self.request(API + "/auth/login", method="POST",
                                      json={"username": user, "password": PASSWORD},
                                      headers={"X-CSRF-Token": csrf}).status_code, 401)

    def test_logout_csrf_origin_session_rotation_and_expiry(self):
        domain, fixture = CASES[0]
        user = fixture["expected"]["actor"]
        response = self.login(user)
        self.assertIn("HttpOnly", response.headers["Set-Cookie"])
        self.assertIn("SameSite=Strict", response.headers["Set-Cookie"])
        old = self.client.get_cookie(COOKIE, domain="127.0.0.1").value
        self.login(user)
        new = self.client.get_cookie(COOKIE, domain="127.0.0.1").value
        self.assertNotEqual(old, new)
        with connect(self.settings.database) as db:
            self.assertIsNone(db.execute("SELECT 1 FROM sessions WHERE token_hash IN (?, ?)", (old, new)).fetchone())
            self.assertEqual(db.execute("SELECT count(*) FROM sessions WHERE account = ?", (user,)).fetchone()[0], 1)
        self.assertEqual(self.request(API + "/auth/logout", method="POST").status_code, 403)
        csrf = self.csrf()
        self.assertEqual(self.request(API + "/auth/logout", method="POST",
                                      headers={"X-CSRF-Token": csrf,
                                               "Origin": "http://other.invalid"}).status_code, 403)
        self.assertEqual(self.request(API + "/auth/logout", method="POST",
                                      headers={"X-CSRF-Token": csrf}).status_code, 204)
        self.assertEqual(self.request(API + "/auth/session").status_code, 401)
        self.login(user)
        with connect(self.settings.database) as db:
            db.execute("UPDATE sessions SET issued = 0 WHERE account = ?", (user,))
        self.assertEqual(self.request(f"{API}/domains/{domain}/assets").status_code, 401)

    def test_login_needs_preauth_csrf_and_throttles_failures(self):
        payload = {"username": "unknown", "password": "bad"}
        path = API + "/auth/login"
        self.assertEqual(self.request(path, method="POST", json=payload).status_code, 403)
        signed = self.request(API + "/auth/csrf").json["csrf"]
        for status in [401] * 5 + [429]:
            self.assertEqual(self.request(path, method="POST", json=payload,
                                          headers={"X-CSRF-Token": signed}).status_code, status)

    def test_html_workflow_for_both_domains(self):
        for domain, fixture in CASES:
            actor = fixture["expected"]
            login = self.request("/login")
            csrf = re.search(r'name="csrf" value="([^"]+)"', login.text)[1]
            result = self.request("/login", method="POST",
                                  data={"username": actor["actor"], "password": PASSWORD, "csrf": csrf})
            self.assertEqual(result.status_code, 303)
            self.assertEqual(result.location, f"/domains/{domain}/dashboard")
            self.assertIn(f'href="/domains/{domain}/explore"', self.request(result.location).text)
            self.assertIn(actor["proposed_action"]["target"], self.request(f"/domains/{domain}/assets").text)
            graph = self.request(f"/domains/{domain}/objects/{actor['proposed_action']['target']}")
            link = f"/domains/{domain}/sources/{actor['visible_source']}/1"
            self.assertIn(f'href="{link}"', graph.text)
            self.assertNotIn(actor["hidden_source"], graph.text)
            self.assertIn(actor["answer_contains"], self.request(link).text)
            self.assertEqual(self.request(f"/domains/{domain}/sources/{actor['hidden_source']}/1").status_code, 404)

    def test_overview_and_graph_follow_domain_visibility(self):
        for domain, fixture in CASES:
            identity = fixture["expected"]
            self.login(identity["actor"])
            overview = self.request("/", follow_redirects=True)
            asset = identity["proposed_action"]["target"]
            self.assertIn("Operations dashboard", overview.text)
            self.assertIn(identity["answer_contains"], overview.text)
            self.assertNotIn("Open explorer", overview.text)
            self.assertNotIn(identity["hidden_source"], overview.text)
            other = next(name for name, _ in CASES if name != domain)
            self.assertNotIn(f"/domains/{other}/explore", overview.text)
            self.assertEqual(self.request(f"/domains/{other}/dashboard").status_code, 404)
            graph = self.request(f"/domains/{domain}/objects/{asset}")
            self.assertIn("Knowledge graph", graph.text)
            self.assertIn(identity["visible_source"], graph.text)
            self.assertNotIn(fixture["sources"][1]["document_id"], graph.text)

    def test_operational_overview_filters_stock_before_rendering(self):
        with connect(self.settings.database) as db:
            seed_inventory(db, "industrial", [
                {"asset": "IND-E1", "facility": "IND-F1", "sku": "VISIBLE-10A", "label": "Visible part",
                 "compartment": "general", "on_hand": 1, "required": 3},
                {"asset": "IND-E1", "facility": "IND-F1", "sku": "RESTRICTED-10A", "label": "Restricted part",
                 "compartment": "restricted", "on_hand": 1, "required": 9},
            ])
        self.login("IND-requester")
        overview = self.request("/", follow_redirects=True)
        self.assertIn("VISIBLE-10A", overview.text)
        self.assertNotIn("RESTRICTED-10A", overview.text)
        self.login("IND-specialist")
        self.assertIn("RESTRICTED-10A", self.request("/", follow_redirects=True).text)
        self.login("WK-requester")
        self.assertNotIn("VISIBLE-10A", self.request("/", follow_redirects=True).text)

    def test_workspace_landing_and_global_context_use_authorised_memberships(self):
        for account, location in (("IND-auditor", "/domains/industrial/security"),
                                  ("workshop-importer", "/domains/workshop/imports")):
            self.login(account)
            self.assertEqual(self.request("/").location, location)
            self.assertEqual(self.request(location.rsplit("/", 1)[0] + "/dashboard").status_code, 404)
        with connect(self.settings.database) as db:
            update_account(db, "MULTI-viewer", "industrial", "viewer", ("general",), self.password_hash)
            update_account(db, "MULTI-viewer", "workshop", "approver", ("general",), self.password_hash)
        self.login("MULTI-viewer")
        self.assertEqual(self.request("/").location, "/domains/industrial/dashboard")
        active = self.request("/search?q=IND-E1&workspace=workshop").text
        self.assertIn("Carton label printer P-04", active)
        self.assertIn('href="/domains/workshop/approvals"', active)
        self.assertNotIn('href="/domains/industrial/approvals"', active)
        self.login("IND-requester")
        denied = self.request("/search?q=WK-E1&workspace=workshop").text
        self.assertNotIn("WK-E1 ·", denied)
        self.assertNotIn('href="/domains/workshop/dashboard"', denied)

    def test_dedicated_workspaces_enforce_existing_policy(self):
        root = "/domains/industrial"
        self.login("IND-requester")
        for path in ("/audit", "/system", "/ontology/IND-E1"):
            self.assertEqual(self.request(root + path).status_code, 200)
        for path in ("/approvals", "/security", "/ontology/IND-D2"):
            self.assertEqual(self.request(root + path).status_code, 404)
        self.login("IND-approver")
        self.assertEqual(self.request(root + "/approvals").status_code, 200)
        self.login("IND-auditor")
        self.assertIn("Recorded Phase 5 evaluation", self.request(root + "/security").text)
        self.assertEqual(self.request(root + "/audit").status_code, 404)
        self.assertEqual(self.request("/domains/workshop/security").status_code, 404)

    def test_document_explorer_and_import_workspace(self):
        for domain, fixture in CASES:
            self.login(fixture["expected"]["actor"])
            root = f"/domains/{domain}"
            source, restricted = fixture["sources"]
            result = self.request(root + "/explore?type=document&order=name")
            self.assertEqual(result.status_code, 200)
            self.assertIn(source["id"], result.text)
            self.assertNotIn(restricted["id"], result.text)
            empty = self.request(root + "/explore", query_string={"q": restricted["document_id"]})
            self.assertIn("No visible objects", empty.text)
            self.assertEqual(self.request(root + "/imports").status_code, 404)
            self.login(domain + "-importer")
            self.assertEqual(self.request(root + "/imports").status_code, 200)
            self.assertEqual(self.request(root + "/explore").status_code, 404)

    def test_probes_host_and_no_database_behavior(self):
        self.assertEqual(self.request("/healthz").json, {"status": "alive"})
        self.assertEqual(self.request("/readyz").json, {"status": "ready"})
        invalid = self.client.get("/healthz", base_url="http://other.invalid")
        self.assertEqual(invalid.status_code, 400)
        missing = self.settings.database.with_name("never-created.sqlite3")
        empty = create_app(Settings(missing)).test_client()
        self.assertEqual(empty.get("/healthz", base_url=HOST).status_code, 200)
        self.assertEqual(empty.get("/readyz", base_url=HOST).status_code, 503)
        self.assertFalse(missing.exists())
