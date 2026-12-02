"""Acesso ao banco: SQLite (local) ou PostgreSQL (nuvem), com o mesmo SQL portável.

As consultas são escritas com '?' como parâmetro; para PostgreSQL o '?' é
convertido em '%s'. Datas são guardadas como texto ISO para funcionar nos dois bancos.
"""
import os
import sqlite3
from decimal import Decimal

from flask import current_app, g


class Connection:
    def __init__(self, dialect, dsn):
        self.dialect = dialect
        if dialect == "sqlite":
            self.raw = sqlite3.connect(dsn)
            self.raw.row_factory = sqlite3.Row
            self.raw.execute("PRAGMA foreign_keys = ON")
        else:
            import psycopg2
            import psycopg2.extras
            self.raw = psycopg2.connect(dsn, cursor_factory=psycopg2.extras.RealDictCursor)

    def _sql(self, sql):
        return sql.replace("?", "%s") if self.dialect == "postgres" else sql

    @staticmethod
    def _clean(row):
        d = dict(row)
        for k, v in d.items():
            if isinstance(v, Decimal):
                d[k] = float(v)
        return d

    def execute(self, sql, params=()):
        cur = self.raw.cursor()
        cur.execute(self._sql(sql), tuple(params))
        return cur

    def query(self, sql, params=()):
        cur = self.execute(sql, params)
        rows = [self._clean(r) for r in cur.fetchall()]
        cur.close()
        return rows

    def query_one(self, sql, params=()):
        rows = self.query(sql, params)
        return rows[0] if rows else None

    def insert(self, sql, params=()):
        """Executa um INSERT e devolve o id gerado."""
        if self.dialect == "sqlite":
            cur = self.execute(sql, params)
            new_id = cur.lastrowid
        else:
            cur = self.execute(sql + " RETURNING id", params)
            new_id = cur.fetchone()["id"]
        cur.close()
        return new_id

    def commit(self):
        self.raw.commit()

    def rollback(self):
        self.raw.rollback()

    def close(self):
        self.raw.close()


class Database:
    def __init__(self, url, base_dir):
        if url.startswith(("postgres://", "postgresql://")):
            self.dialect, self.dsn = "postgres", url
        elif url.startswith("sqlite:///"):
            path = url[len("sqlite:///"):]
            if path != ":memory:" and not os.path.isabs(path):
                path = os.path.join(base_dir, path)
            self.dialect, self.dsn = "sqlite", path
        else:
            raise ValueError("DATABASE_URL inválida: use sqlite:/// ou postgresql://")

    def connect(self):
        return Connection(self.dialect, self.dsn)

    def init_schema(self):
        from models.schema import schema_statements
        conn = self.connect()
        try:
            for stmt in schema_statements(self.dialect):
                conn.execute(stmt).close()
            conn.commit()
        finally:
            conn.close()


def get_conn():
    """Conexão da requisição atual (aberta sob demanda)."""
    if "db_conn" not in g:
        g.db_conn = current_app.extensions["fitflow_db"].connect()
    return g.db_conn


def close_conn(exc=None):
    conn = g.pop("db_conn", None)
    if conn is not None:
        if exc is not None:
            conn.rollback()
        conn.close()
