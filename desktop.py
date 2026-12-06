"""desktop.py: interface #3, a desktop window with Toga (BeeWare).

Slide topic: "Interface 3: the desktop" (widgets and event handlers).

How to run:
    uv run python desktop.py

Toga runs an EVENT LOOP: it waits for clicks and calls our handler
functions. Our handlers call core, then refresh what's on screen.
"""

import toga
from toga.style import Pack
from toga.style.pack import COLUMN, ROW

import core


def build(app):
    """Create every widget, wire up the button, and return the main box.

    Widgets are local variables, and the handlers below are defined inside
    build() so they can see them (no global variables needed).
    """
    name_input = toga.TextInput(placeholder="Name", style=Pack(flex=2))
    # NumberInput.value is a Decimal (or None when the box is empty).
    amount_input = toga.NumberInput(step=0.01, min=0, style=Pack(flex=1))
    category_input = toga.TextInput(placeholder="Category", style=Pack(flex=1))
    message_label = toga.Label("")

    items_table = toga.Table(columns=["Name", "Amount", "Category", "Added"], style=Pack(flex=3))
    totals_table = toga.Table(columns=["Category", "Total", "Count"], style=Pack(flex=1))

    def refresh():
        """Re-read everything from core and put it in the two tables."""
        items_table.data = [
            (item.name, f"${item.amount:.2f}", item.category, item.created_at)
            for item in core.list_items()
        ]
        totals_table.data = [
            (row["category"], f"${row['total']:.2f}", row["count"])
            for row in core.summary_by_category()
        ]

    def add_clicked(button):
        """Runs when the Add button is pressed. Toga passes us the button."""
        if amount_input.value is None:
            message_label.text = "Please enter an amount."
            return
        try:
            # float() turns the Decimal into the plain number core expects.
            item = core.add_item(
                name_input.value,
                float(amount_input.value),
                category_input.value or "Uncategorized",
            )
        except ValueError as error:
            message_label.text = str(error)
            return
        message_label.text = f"Added {item.name}."
        name_input.value = ""
        amount_input.value = None
        refresh()

    # Note: on_press=add_clicked, NOT add_clicked(). We hand Toga the
    # function itself; Toga calls it later, when the button is clicked.
    add_button = toga.Button("Add", on_press=add_clicked)

    form_row = toga.Box(
        children=[name_input, amount_input, category_input, add_button],
        style=Pack(direction=ROW, margin_bottom=10),
    )
    main_box = toga.Box(
        children=[form_row, message_label, items_table, toga.Label("Totals by category"), totals_table],
        style=Pack(direction=COLUMN, margin=10),
    )

    core.init_db()
    refresh()
    return main_box


def main():
    return toga.App("Expense Tracker", "org.tech901.expensetracker", startup=build)


if __name__ == "__main__":
    main().main_loop()
