"""A thin database layer that speaks to SQLite (default) or PostgreSQL with the same SQL.

Write queries with `?` placeholders; they are converted to `%s` for PostgreSQL.
Every request gets a Conn (see http.py) that commits when the handler returns
and rolls back if it raises.
"""
from __future__ import annotations

import json
import queue
import re
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from . import config

SCHEMA = Path(__file__).with_name("schema.sql")

# Add new migrations to the END of this list; never edit an old one.
# Each entry is SQL text ({pk} and {blob} are replaced per database).
MIGRATIONS: list[str] = [
    SCHEMA.read_text(encoding="utf-8"),
    "ALTER TABLE files ADD COLUMN content {blob}",   # 2: file bytes stored in the database
    (Path(__file__).with_name("migrations") / "003_catalog.sql").read_text(encoding="utf-8"),  # 3: divisions, course metadata
    (Path(__file__).with_name("migrations") / "004_content.sql").read_text(encoding="utf-8"),  # 4: content import marker
    (Path(__file__).with_name("migrations") / "005_security.sql").read_text(encoding="utf-8"),  # 5: sessions, rate limits, resets
    (Path(__file__).with_name("migrations") / "006_paths_skills.sql").read_text(encoding="utf-8"),  # 6: skills, learning paths
    (Path(__file__).with_name("migrations") / "007_path_details.sql").read_text(encoding="utf-8"),  # 7: path area, entry, related
]


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def dumps(v: Any) -> str:
    return json.dumps(v, ensure_ascii=False)


def loads(s: str | None, default: Any = None) -> Any:
    if s is None or s == "":
        return default
    try:
        return json.loads(s)
    except (TypeError, ValueError):
        return default


class Conn:
    def __init__(self, raw, is_pg: bool):
        self.raw = raw
        self.is_pg = is_pg

    def _sql(self, sql: str) -> str:
        return sql.replace("?", "%s") if self.is_pg else sql

    def _cursor(self, sql: str, params: tuple | list = ()):
        cur = self.raw.cursor()
        cur.execute(self._sql(sql), tuple(params))
        return cur

    def all(self, sql: str, *params) -> list[dict]:
        cur = self._cursor(sql, params)
        if cur.description is None:
            return []
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]

    def one(self, sql: str, *params) -> dict | None:
        rows = self.all(sql, *params)
        return rows[0] if rows else None

    def value(self, sql: str, *params) -> Any:
        row = self.one(sql, *params)
        return next(iter(row.values())) if row else None

    def run(self, sql: str, *params) -> int:
        cur = self._cursor(sql, params)
        return cur.rowcount

    def insert(self, table: str, **fields) -> int:
        cols = ", ".join(fields)
        marks = ", ".join("?" for _ in fields)
        row = self.one(f"INSERT INTO {table} ({cols}) VALUES ({marks}) RETURNING id", *fields.values())
        return int(row["id"])

    def update(self, table: str, row_id: int, **fields) -> None:
        if not fields:
            return
        sets = ", ".join(f"{k} = ?" for k in fields)
        self.run(f"UPDATE {table} SET {sets} WHERE id = ?", *fields.values(), row_id)

    def next_position(self, table: str, parent_col: str, parent_id: int) -> int:
        v = self.value(f"SELECT MAX(position) AS m FROM {table} WHERE {parent_col} = ?", parent_id)
        return (v if v is not None else -1) + 1


class Database:
    def __init__(self, url: str):
        self.url = url
        self.is_pg = url.startswith(("postgres://", "postgresql://"))
        self._pool: queue.LifoQueue = queue.LifoQueue(maxsize=10)
        self._lock = threading.Lock()
        if not self.is_pg:
            self.path = url.split("sqlite:///", 1)[1]
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)

    def _open(self):
        if self.is_pg:
            import psycopg  # pip install "psycopg[binary]"
            return psycopg.connect(self.url)
        raw = sqlite3.connect(self.path, timeout=15, check_same_thread=False)
        raw.execute("PRAGMA foreign_keys = ON")
        raw.execute("PRAGMA journal_mode = WAL")
        return raw

    def _pooled_pg(self):
        """A pooled PostgreSQL connection that still works. Serverless databases such as
        Neon close idle connections, so check each one before handing it out."""
        while True:
            try:
                raw = self._pool.get_nowait()
            except queue.Empty:
                return self._open()
            try:
                if not raw.closed:
                    raw.execute("SELECT 1")
                    raw.rollback()
                    return raw
            except Exception:
                pass
            try:
                raw.close()
            except Exception:
                pass

    @contextmanager
    def connect(self) -> Iterator[Conn]:
        raw = self._pooled_pg() if self.is_pg else self._open()
        conn = Conn(raw, self.is_pg)
        healthy = True
        try:
            yield conn
            raw.commit()
        except BaseException:
            try:
                raw.rollback()
            except Exception:
                healthy = False
            raise
        finally:
            if self.is_pg:
                if healthy and not raw.closed:
                    try:
                        self._pool.put_nowait(raw)
                    except queue.Full:
                        raw.close()
                else:
                    try:
                        raw.close()
                    except Exception:
                        pass
            else:
                raw.close()

    def migrate(self) -> None:
        pk = "BIGSERIAL PRIMARY KEY" if self.is_pg else "INTEGER PRIMARY KEY AUTOINCREMENT"
        blob = "BYTEA" if self.is_pg else "BLOB"
        with self._lock, self.connect() as c:
            c.run("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER NOT NULL)")
            current = c.value("SELECT MAX(version) AS v FROM schema_version") or 0
            for i, sql in enumerate(MIGRATIONS, start=1):
                if i <= current:
                    continue
                clean = re.sub(r"--[^\n]*", "", sql.replace("{pk}", pk).replace("{blob}", blob))
                for stmt in [s.strip() for s in clean.split(";")]:
                    if stmt:
                        c.run(stmt)
                c.run("INSERT INTO schema_version (version) VALUES (?)", i)


db = Database(config.DATABASE_URL)
