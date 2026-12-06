"""core.py: the logic and the database. The "one core" every interface uses.

Slide topic: "One core, three interfaces" / SQLite basics.

How to run: core has no menu or window of its own. Test it with:
    uv run pytest

THE ONE RULE: core NEVER prints, reads input, draws, or serves.
It only takes values in and gives values back. That is why the CLI,
the web app, the desktop app and Streamlit can all share it.
"""

import os
import sqlite3
from dataclasses import dataclass
from datetime import datetime

# Only these column names may be used for sorting. Column names can't be
# "?" placeholders, so we check against this list instead (blocks SQL injection).
SORTABLE_COLUMNS = ["created_at", "name", "amount", "category"]


# A dataclass writes __init__ and __repr__ for us from the fields below.
@dataclass
class Item:
    id: int
    name: str
    amount: float
    category: str
    created_at: str

    def to_dict(self) -> dict:
        """Return the item as a plain dict (handy for JSON and tables)."""
        return {
            "id": self.id,
            "name": self.name,
            "amount": self.amount,
            "category": self.category,
            "created_at": self.created_at,
        }


def get_db_path() -> str:
    """Read the database file name from the ITEMS_DB env var.

    We read it on every call (not once at import) so tests can point
    at a temporary database.
    """
    return os.environ.get("ITEMS_DB", "items.db")


def connect() -> sqlite3.Connection:
    """Open a NEW connection. Each function opens its own and closes it,
    which keeps things safe when FastAPI runs requests on different threads."""
    return sqlite3.connect(get_db_path())


def init_db() -> None:
    """Create the items table if it doesn't exist yet."""
    conn = connect()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL DEFAULT 'Uncategorized',
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def add_item(name, amount, category="Uncategorized") -> Item:
    """Validate, save one item, and return it as an Item."""
    name = str(name).strip()
    if not name:
        raise ValueError("Name can't be empty.")

    try:
        amount = float(amount)
    except (TypeError, ValueError):
        raise ValueError(f"Amount must be a number, not {amount!r}.")
    if amount <= 0:
        raise ValueError("Amount must be greater than 0.")

    # An empty category falls back to the default.
    category = str(category).strip() or "Uncategorized"

    # ISO 8601 text ("2026-12-06T14:30:00") sorts correctly as plain text.
    created_at = datetime.now().isoformat(timespec="seconds")

    init_db()  # safe to call every time; makes sure the table exists
    conn = connect()
    try:
        cursor = conn.execute(
            "INSERT INTO items (name, amount, category, created_at) VALUES (?, ?, ?, ?)",
            (name, amount, category, created_at),
        )
        conn.commit()
        new_id = cursor.lastrowid
    finally:
        conn.close()

    return Item(new_id, name, amount, category, created_at)


def list_items(sort_by="created_at", descending=True) -> list[Item]:
    """Return every item, sorted by one of SORTABLE_COLUMNS."""
    if sort_by not in SORTABLE_COLUMNS:
        raise ValueError(f"Can't sort by {sort_by!r}. Choose one of: {', '.join(SORTABLE_COLUMNS)}.")

    direction = "DESC" if descending else "ASC"
    # Safe to put sort_by in the string: we just checked it against the whitelist.
    # "id" is a tie-breaker so items added in the same second keep a stable order.
    sql = f"SELECT id, name, amount, category, created_at FROM items ORDER BY {sort_by} {direction}, id {direction}"

    init_db()
    conn = connect()
    try:
        rows = conn.execute(sql).fetchall()
    finally:
        conn.close()

    # Each row is a tuple like (1, "Coffee", 3.5, "Food", "2026-..."),
    # and *row unpacks it into the Item's five fields.
    return [Item(*row) for row in rows]


def summary_by_category() -> list[dict]:
    """Return total and count per category, biggest total first."""
    init_db()
    conn = connect()
    try:
        rows = conn.execute(
            """
            SELECT category, SUM(amount), COUNT(*)
            FROM items
            GROUP BY category
            ORDER BY SUM(amount) DESC
            """
        ).fetchall()
    finally:
        conn.close()

    summary = []
    for category, total, count in rows:
        summary.append({"category": category, "total": round(total, 2), "count": count})
    return summary
