"""cli.py: interface #1, the terminal.

Slide topic: "Interface 1: the command line" (input() and print()).

How to run:
    uv run python cli.py

All the printing and asking happens HERE. core.py just does the work.
"""

import core


def show_items(items):
    """Print items as simple lined-up columns."""
    if not items:
        print("No items yet.")
        return
    for item in items:
        print(f"{item.id:>3}  {item.name:<20} ${item.amount:>8.2f}  {item.category:<15} {item.created_at}")


def add_menu():
    name = input("Name: ")
    amount = input("Amount: ")
    category = input("Category (press Enter for Uncategorized): ")
    try:
        item = core.add_item(name, amount, category or "Uncategorized")
        print(f"Added: {item.name} (${item.amount:.2f})")
    except ValueError as error:
        # core raises ValueError with a friendly message; we just show it.
        print(f"Oops: {error}")


def list_menu():
    print("Sort by:", ", ".join(core.SORTABLE_COLUMNS))
    sort_by = input("Sort by [created_at]: ") or "created_at"
    descending = input("Newest/biggest first? (y/n) [y]: ").lower() != "n"
    try:
        show_items(core.list_items(sort_by, descending))
    except ValueError as error:
        print(f"Oops: {error}")


def summary_menu():
    for row in core.summary_by_category():
        print(f"{row['category']:<15} ${row['total']:>9.2f}  ({row['count']} items)")


def main():
    core.init_db()
    while True:
        print("\n1) Add  2) List  3) Summary  4) Quit")
        choice = input("Choose: ").strip()
        if choice == "1":
            add_menu()
        elif choice == "2":
            list_menu()
        elif choice == "3":
            summary_menu()
        elif choice == "4":
            print("Bye!")
            break
        else:
            print("Please type 1, 2, 3 or 4.")


if __name__ == "__main__":
    main()
