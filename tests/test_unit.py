import sqlite3
import tempfile
import unittest
from pathlib import Path

from sovereign.config import Settings
from sovereign.db import SCHEMA, connect, migrate, transaction
from sovereign.errors import Problem
from sovereign.identity import ABSOLUTE, IDLE, digest, session_account
from sovereign.ingest import parse, validate


class SettingsTests(unittest.TestCase):
    def test_origin_uses_literal_loopback(self):
        self.assertEqual(Settings(port=8766).origin, "http://127.0.0.1:8766")

    def test_invalid_port(self):
        for value in (0, 1023, 65536):
            with self.subTest(value=value), self.assertRaises(ValueError):
                Settings(port=value)


class ParsingTests(unittest.TestCase):
    def test_rejects_duplicate_keys_everywhere(self):
        for raw in (b'{"id":1,"id":2}', b'{"foo":[{"id":1,"id":2}]}'):
            with self.subTest(raw=raw), self.assertRaises(Problem):
                parse(raw)

    def test_rejects_invalid_utf8_and_deep_json(self):
        for raw in (b'\xff', b"[" * 2000):
            with self.subTest(raw=raw), self.assertRaises(Problem):
                parse(raw)

    def test_type_checked_before_database(self):
        for invalid in (None, [], {"schema_version": True}):
            with self.subTest(invalid=invalid), self.assertRaises(Problem):
                validate(invalid, "industrial")


class PersistenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name, "app.sqlite3")
        migrate(self.path)

    def test_migration_idempotent_and_foreign_keys_enabled(self):
        with connect(self.path) as db:
            key = db.execute("SELECT value FROM application_settings").fetchone()[0]
        migrate(self.path)
        with connect(self.path) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], SCHEMA)
            self.assertEqual(db.execute("PRAGMA journal_mode").fetchone()[0], "wal")
            self.assertEqual(db.execute("SELECT value FROM application_settings").fetchone()[0], key)
            self.assertEqual(db.execute("PRAGMA foreign_keys").fetchone()[0], 1)
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO edges VALUES ('fake','A','contains','B','general')")

    def test_reader_does_not_create_missing_database(self):
        missing_path = self.path.with_name("missing.sqlite3")
        with self.assertRaises(sqlite3.OperationalError), connect(missing_path):
            self.fail("opened missing database")
        self.assertFalse(missing_path.exists())

    def test_transaction_rolls_back_failure(self):
        with connect(self.path) as db:
            with self.assertRaises(RuntimeError), transaction(db, write=True):
                db.execute("INSERT INTO domains VALUES ('industrial')")
                raise RuntimeError("stop")
            self.assertEqual(db.execute("SELECT count(*) FROM domains").fetchone()[0], 0)

    def test_future_schema_version_is_rejected(self):
        with connect(self.path) as db:
            db.execute("PRAGMA user_version = 200")
        with self.assertRaises(RuntimeError):
            migrate(self.path)

    def test_session_boundaries_and_idle_refresh(self):
        token = "x" * 43
        with connect(self.path) as db:
            db.execute("INSERT INTO accounts VALUES ('actor','unused',1)")
            db.execute("INSERT INTO sessions VALUES (?, 'actor', 100, 100)", (digest(token),))
            self.assertEqual(session_account(db, token, now=100 + IDLE - 1), "actor")
            self.assertEqual(db.execute("SELECT last_seen FROM sessions").fetchone()[0], 100 + IDLE - 1)
            self.assertIsNone(session_account(db, token, now=100 + IDLE * 2 - 1))
            db.execute("UPDATE sessions SET last_seen = ?", (100 + ABSOLUTE - 1,))
            self.assertIsNone(session_account(db, token, now=100 + ABSOLUTE))
            self.assertIsNone(session_account(db, "malformed", now=100))
