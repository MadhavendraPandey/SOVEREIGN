import tempfile
import unittest
from pathlib import Path

from sovereign.catalog import graph
from sovereign.db import connect
from sovereign.demo import active, batches, provision
from sovereign.identity import scope


class DemoTests(unittest.TestCase):
    def test_generated_packs_have_stable_relationships(self):
        for domain, prefix in [("industrial", "IND"), ("workshop", "WK")]:
            records = list(batches(domain, "quick", 2))
            self.assertEqual(records, list(batches(domain, "quick", 2)))
            pack, inventory = records[0]
            self.assertEqual(len(pack["sources"]), 5)
            self.assertEqual(inventory["asset"], prefix + "-E7-01")
            for source in pack["sources"]:
                self.assertEqual(source["asset_id"], inventory["asset"])
                self.assertIn({"from": source["document_id"], "to": source["asset_id"], "type": "describes"},
                              pack["edges"])

    def test_reprovision_keeps_previous_and_unrelated_data_with_correct_scope(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            demo = root / "project"
            demo.mkdir()
            unrelated = root / "unrelated.sqlite3"
            unrelated.write_bytes(b"independent")
            first = provision(demo, "quick", ("industrial",), "fixture-password-hash")
            _, snapshot = active(demo)
            second = provision(demo, "quick", ("industrial",), "fixture-password-hash")
            _, current = active(demo)
            self.assertNotEqual(snapshot, current)
            self.assertEqual(first["counts"], second["counts"])
            self.assertEqual(unrelated.read_bytes(), b"independent")
            self.assertTrue(snapshot.exists())
            with connect(current) as db:
                self.assertFalse(db.execute("PRAGMA foreign_key_check").fetchall())
                requester = scope(db, "IND-requester", "industrial", "browse")
                specialist = scope(db, "IND-specialist", "industrial", "browse")
                def nodes(access):
                    return {row["id"] for row in graph(db, access, "IND-E7-01", 1)["nodes"]}
                self.assertNotIn("IND-D7-01-5", nodes(requester))
                self.assertIn("IND-D7-01-5", nodes(specialist))
                self.assertEqual(db.execute("SELECT count(*) FROM maintenance_orders").fetchone()[0], 0)
