import json
import secrets
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from .chunks import backfill

MIGRATIONS = Path(__file__).with_name("migrations")
SCHEMA = 5


@contextmanager
def connect(path):
    # Opening an absent DB during a request must never create a new data store.
    database = sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True,
                               isolation_level=None, timeout=2)
    database.row_factory = sqlite3.Row
    try:
        database.execute("PRAGMA foreign_keys = ON")
        yield database
    finally:
        database.close()


@contextmanager
def transaction(db, *, write=False):
    db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
    try:
        yield
        db.commit()
    except BaseException:
        db.rollback()
        raise


def migrate(path):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    path.touch(exist_ok=True, mode=0o600)
    with connect(path) as db:
        db.execute("PRAGMA journal_mode = WAL").fetchone()
        with transaction(db, write=True):
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version > SCHEMA:
                raise RuntimeError("Database schema is newer than this application.")
            for number in range(version + 1, SCHEMA + 1):
                sql = next(MIGRATIONS.glob(f"{number:03d}_*.sql")).read_text(encoding="utf-8")
                statement = ""
                for line in sql.splitlines(keepends=True):
                    statement += line
                    if sqlite3.complete_statement(statement):
                        db.execute(statement)
                        statement = ""
                if statement.strip():
                    raise RuntimeError("Incomplete migration statement.")
                if number == 2:
                    backfill(db)
                if number == 4:
                    from .security_audit import seal_existing
                    seal_existing(db)
                db.execute(f"PRAGMA user_version = {number}")
            db.execute(
                "INSERT OR IGNORE INTO application_settings VALUES ('csrf_key', ?)",
                (secrets.token_hex(32),),
            )


def check_schema(db):
    if db.execute("PRAGMA user_version").fetchone()[0] != SCHEMA:
        raise RuntimeError("Database schema mismatch. Run the migrate command.")
    if not db.execute("SELECT 1 FROM application_settings WHERE key = 'csrf_key'").fetchone():
        raise RuntimeError("Database initialization incomplete.")
    db.execute("SELECT 1 FROM domains LIMIT 1").fetchone()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False)
