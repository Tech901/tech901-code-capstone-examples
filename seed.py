"""seed.py: put a few sample rows in the database so the demos have data.

Slide topic: SQLite basics (open items.db in DB Browser for SQLite afterward).

How to run:
    uv run python seed.py
Running it twice adds the rows twice. Delete items.db to start fresh.
"""

import core

SAMPLE_ITEMS = [
    ("Coffee", 3.75, "Food"),
    ("Bus pass", 50.00, "Transport"),
    ("Python book", 39.99, "School"),
    ("Lunch", 12.50, "Food"),
    ("Phone bill", 45.00, "Utilities"),
    ("Groceries", 68.20, "Food"),
]


def main():
    core.init_db()
    for name, amount, category in SAMPLE_ITEMS:
        core.add_item(name, amount, category)
    print(f"Added {len(SAMPLE_ITEMS)} sample items to {core.get_db_path()}")


if __name__ == "__main__":
    main()
