"""SQLite database for portfolio holdings."""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "portfolio.db"


def _conn():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    with _conn() as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS holdings (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol   TEXT    NOT NULL UNIQUE COLLATE NOCASE,
                name     TEXT    DEFAULT '',
                cost_basis REAL  NOT NULL,
                quantity   REAL  NOT NULL,
                currency   TEXT  DEFAULT 'USD',
                added_date TEXT  DEFAULT (datetime('now','localtime'))
            )
        """)


def add_holding(symbol: str, name: str, cost_basis: float,
                quantity: float, currency: str = "USD") -> bool:
    with _conn() as c:
        c.execute("""
            INSERT INTO holdings (symbol, name, cost_basis, quantity, currency)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(symbol) DO UPDATE SET
                name       = excluded.name,
                cost_basis = excluded.cost_basis,
                quantity   = excluded.quantity,
                currency   = excluded.currency
        """, (symbol.strip().upper(), name, cost_basis, quantity, currency))
    return True


def get_all_holdings() -> list[dict]:
    with _conn() as c:
        rows = c.execute("SELECT * FROM holdings ORDER BY id").fetchall()
    return [dict(r) for r in rows]


def delete_holding(symbol: str):
    with _conn() as c:
        c.execute("DELETE FROM holdings WHERE symbol = ?",
                  (symbol.strip().upper(),))


def update_holding(symbol: str, **kwargs):
    allowed = {"cost_basis", "quantity", "name", "currency"}
    updates = {k: v for k, v in kwargs.items() if k in allowed and v is not None}
    if not updates:
        return
    clause = ", ".join(f"{k} = ?" for k in updates)
    vals = list(updates.values()) + [symbol.strip().upper()]
    with _conn() as c:
        c.execute(f"UPDATE holdings SET {clause} WHERE symbol = ?", vals)
