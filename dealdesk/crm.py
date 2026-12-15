"""Tiny SQLite CRM: every processed email and every brand we've seen."""
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .schemas import Result

DB_PATH = Path(__file__).resolve().parent.parent / "dealdesk.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS brands (
    domain TEXT PRIMARY KEY, name TEXT, status TEXT, web_summary TEXT, last_seen TEXT
);
CREATE TABLE IF NOT EXISTS emails (
    id TEXT PRIMARY KEY, sender TEXT, subject TEXT, category TEXT, confidence REAL,
    terms TEXT, flags TEXT, draft TEXT, approved INTEGER DEFAULT 0, backend TEXT, created TEXT
);
"""


def connect(path: Path = DB_PATH):
    con = sqlite3.connect(path)
    con.executescript(SCHEMA)
    return con


def save(result: Result, approved: bool = False, path: Path = DB_PATH):
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    bc, tri = result.brand_check, result.triage
    with connect(path) as con:
        con.execute("INSERT OR REPLACE INTO brands VALUES (?,?,?,?,?)",
                    (bc.sender_domain, bc.claimed_brand, bc.status, bc.web_summary, now))
        con.execute("INSERT OR REPLACE INTO emails VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (result.email.id, result.email.sender, result.email.subject, tri.category, tri.confidence,
                     tri.terms.model_dump_json() if tri.terms else None,
                     json.dumps([f.model_dump() for f in result.flags]), result.draft, int(approved),
                     result.backend, now))


def rows(table: str, path: Path = DB_PATH):
    assert table in ("brands", "emails")
    with connect(path) as con:
        con.row_factory = sqlite3.Row
        return [dict(r) for r in con.execute(f"SELECT * FROM {table} ORDER BY rowid DESC")]
