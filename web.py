"""web.py: interface #2, a web API and page with FastAPI.

Slide topic: "Interface 2: the web" (HTTP, routes, JSON).

How to run:
    uv run uvicorn web:app --reload
Then open:
    http://127.0.0.1:8000          the HTML page with a form and a table
    http://127.0.0.1:8000/docs     FastAPI's automatic, clickable API docs

The simplest possible version of this file is just:
    app = FastAPI()

    @app.get("/items")
    def read_items():
        return core.list_items()
Everything else below builds on that.
"""

import html

from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel

import core

app = FastAPI(title="Expense Tracker")


# ---------- JSON API (used by programs, and by /docs) ----------


@app.get("/items")
def read_items(sort_by: str = "created_at", descending: bool = True):
    # Query params come from the URL: /items?sort_by=amount&descending=false
    try:
        return core.list_items(sort_by, descending)
    except ValueError as error:
        # 400 Bad Request = "the client sent something we can't use"
        raise HTTPException(status_code=400, detail=str(error))


# Pydantic checks the incoming JSON for us: name must be text, amount a number.
class NewItem(BaseModel):
    name: str
    amount: float
    category: str = "Uncategorized"


@app.post("/items", status_code=201)
def create_item(new_item: NewItem):
    try:
        return core.add_item(new_item.name, new_item.amount, new_item.category)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.get("/summary")
def read_summary():
    return core.summary_by_category()


# ---------- HTML page (used by people in a browser) ----------


def render_page(error_message=""):
    """Build the whole HTML page as one string."""
    rows = ""
    for item in core.list_items():
        # html.escape stops someone typing <script> into the name box.
        rows += (
            f"<tr><td>{html.escape(item.name)}</td>"
            f"<td>${item.amount:.2f}</td>"
            f"<td>{html.escape(item.category)}</td>"
            f"<td>{item.created_at}</td></tr>\n"
        )

    error_html = f'<p style="color: red">{html.escape(error_message)}</p>' if error_message else ""

    return f"""<!doctype html>
<html>
<head><meta charset="utf-8"><title>Expense Tracker</title>
<style>
  body {{ font-family: sans-serif; margin: 2rem; }}
  td, th {{ padding: 4px 12px; border-bottom: 1px solid #ccc; text-align: left; }}
</style>
</head>
<body>
  <h1>Expense Tracker</h1>
  {error_html}
  <form method="post" action="/add">
    <input name="name" placeholder="Name" required>
    <input name="amount" placeholder="Amount" type="number" step="0.01" required>
    <input name="category" placeholder="Category">
    <button type="submit">Add</button>
  </form>
  <table>
    <tr><th>Name</th><th>Amount</th><th>Category</th><th>Added</th></tr>
    {rows}
  </table>
  <p><a href="/docs">API docs</a> · <a href="/summary">Summary (JSON)</a></p>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def home():
    return render_page()


# A plain HTML <form> sends "form data", not JSON, so we use Form() here.
@app.post("/add", response_class=HTMLResponse)
def add_from_form(name: str = Form(), amount: str = Form(), category: str = Form("")):
    try:
        core.add_item(name, amount, category or "Uncategorized")
    except ValueError as error:
        return HTMLResponse(render_page(str(error)), status_code=400)
    # 303 tells the browser "now GET the home page", so refreshing
    # the page doesn't submit the form a second time.
    return RedirectResponse("/", status_code=303)
