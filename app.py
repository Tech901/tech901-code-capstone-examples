"""app.py: bonus interface, a data app with Streamlit.

Slide topic: "Bonus: Streamlit" (the whole script reruns on every click).

How to run:
    uv run streamlit run app.py
Streamlit opens http://localhost:8501 in your browser.

Surprise for beginners: Streamlit runs this file from TOP TO BOTTOM again
every time you click a button or change a widget. No event loop, no handlers.
"""

import streamlit as st

import core

core.init_db()

st.title("Expense Tracker")

# A form groups the inputs so the script only reruns when "Add" is pressed,
# not on every keystroke.
with st.form("add_item", clear_on_submit=True):
    name = st.text_input("Name")
    amount = st.number_input("Amount", min_value=0.0, step=0.01, format="%.2f")
    category = st.text_input("Category", placeholder="Uncategorized")
    submitted = st.form_submit_button("Add")

if submitted:
    try:
        item = core.add_item(name, amount, category or "Uncategorized")
        st.success(f"Added {item.name}.")
    except ValueError as error:
        st.error(str(error))

# Because the whole script reruns, this always shows the latest data.
st.subheader("Items")
items = core.list_items()
if items:
    rows = []
    for item in items:
        row = item.to_dict()
        row["amount"] = f"${item.amount:.2f}"  # show money as $3.50, not 3.5000
        rows.append(row)
    st.table(rows)
else:
    st.write("No items yet.")

st.subheader("Totals by category")
summary = core.summary_by_category()
if summary:
    st.bar_chart(summary, x="category", y="total")
