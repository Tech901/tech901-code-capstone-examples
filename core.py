"""core.py: the logic and the database. The "one core" every interface uses.

Slide topic: "One core, three interfaces" / SQLite basics.

How to run: core has no menu or window of its own. Test it with:
    uv run pytest

THE ONE RULE: core NEVER prints, reads input, draws, or serves.
It only takes values in and gives values back.
"""

# TODO: import sqlite3, os, dataclass and datetime
# TODO: Item dataclass (id, name, amount, category, created_at) with to_dict()
# TODO: init_db()
# TODO: add_item(name, amount, category="Uncategorized") -> Item
# TODO: list_items(sort_by="created_at", descending=True) -> list[Item]
# TODO: summary_by_category() -> list[dict]
