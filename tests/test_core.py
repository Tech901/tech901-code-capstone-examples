"""tests/test_core.py: automated checks for core.py.

Slide topic: "Testing the core" (a core with no print/input is easy to test).

How to run:
    uv run pytest
"""

import pytest

import core


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """Point every test at its own empty database file in a temp folder,
    so tests never touch your real items.db."""
    monkeypatch.setenv("ITEMS_DB", str(tmp_path / "test_items.db"))
    core.init_db()


def test_add_item_returns_item():
    item = core.add_item("Coffee", 3.50, "Food")
    assert item.id == 1
    assert item.name == "Coffee"
    assert item.amount == 3.50
    assert item.category == "Food"
    assert item.created_at  # filled in automatically


def test_default_category():
    item = core.add_item("Mystery", 1)
    assert item.category == "Uncategorized"


def test_amount_can_be_text_number():
    # input() always gives text, so core accepts "4.25" too.
    item = core.add_item("Snack", "4.25")
    assert item.amount == 4.25


def test_empty_name_is_rejected():
    with pytest.raises(ValueError):
        core.add_item("   ", 5)


@pytest.mark.parametrize("bad_amount", [0, -3, "abc", None])
def test_bad_amount_is_rejected(bad_amount):
    with pytest.raises(ValueError):
        core.add_item("Thing", bad_amount)


def test_list_items_newest_first_by_default():
    core.add_item("First", 1)
    core.add_item("Second", 2)
    names = [item.name for item in core.list_items()]
    assert names == ["Second", "First"]


def test_list_items_sort_by_amount_ascending():
    core.add_item("Big", 100)
    core.add_item("Small", 1)
    core.add_item("Medium", 10)
    names = [item.name for item in core.list_items(sort_by="amount", descending=False)]
    assert names == ["Small", "Medium", "Big"]


def test_list_items_rejects_unknown_column():
    with pytest.raises(ValueError):
        core.list_items(sort_by="amount; DROP TABLE items")


def test_summary_by_category():
    core.add_item("Coffee", 3, "Food")
    core.add_item("Lunch", 12, "Food")
    core.add_item("Bus", 2, "Transport")
    summary = core.summary_by_category()
    assert summary == [
        {"category": "Food", "total": 15.0, "count": 2},
        {"category": "Transport", "total": 2.0, "count": 1},
    ]


def test_to_dict():
    item = core.add_item("Book", 20, "School")
    data = item.to_dict()
    assert data["name"] == "Book"
    assert set(data) == {"id", "name", "amount", "category", "created_at"}
