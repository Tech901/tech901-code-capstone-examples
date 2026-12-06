# Instructor Notes: One Core, Three Interfaces

A 3-hour capstone kickoff. You live-code one app several ways: one core with thin interfaces on top.

| Block | Stage(s) | Minutes | Checkpoint tag |
|---|---|---|---|
| Core + CLI (including `uv init`) | 0, 1, 2 | ~50 | `stage-1-core`, `stage-2-cli` |
| HTTP primer + uv primer + FastAPI | 3 | ~55 | `stage-3-web` |
| Toga desktop | 4 | ~40 | `stage-4-desktop` |
| Streamlit + wrap-up | 5 | ~15 | `stage-5-streamlit` |

That's about 160 minutes, which leaves about 20 minutes for breaks and questions.

**If live coding stalls**, open a second terminal and jump ahead:

```bash
git stash            # keep what you typed, if you want it later
git checkout stage-3-web
uv sync              # makes .venv match that stage's packages
```

**The one rule to repeat all session:** `core.py` never prints, reads input, draws, or serves.

---

## Before class (setup checklist)

- [ ] `uv --version` works on the demo machine (and student machines if they follow along).
- [ ] Run `uv sync` once on `main` while you have good Wi-Fi, so the uv cache already has FastAPI, Toga and Streamlit downloaded.
- [ ] Install [DB Browser for SQLite](https://sqlitebrowser.org/) for the database demo.
- [ ] Linux students only: install Toga's system packages before class (see Stage 4).
- [ ] Start from an empty folder for the live `uv init`, or check out `stage-0-skeleton`.

---

## Stage 0 + 1: `uv init` and the core (~35 min) → tag `stage-1-core`

**Goal:** students see a project get created, then write the core that never prints.

**Live-coding order**

1. In an empty folder, run `uv init --no-package --name expense-tracker-demo --python 3.13`. Show the files it made: `pyproject.toml`, `.python-version`, `main.py`, `README.md`, `.gitignore`, and `.git`.
   - Why `--no-package`: in uv 0.13, plain `uv init` (and even `uv init --app`) creates a `src/` package layout. `--no-package` gives the simple one-file-per-script layout we want.
   - Why `--python 3.13`: it writes `3.13` to `.python-version`, the version uv installs. (The optional pygame extra has no Mac wheels for 3.14+ yet.)
   - Open `pyproject.toml` and change `requires-python = ">=3.13"` to `">=3.11"`. The `.python-version` file says what *we* use; `requires-python` says the *oldest* Python the code works on.
   - Delete `main.py`. Add `items.db` to `.gitignore`.
2. Show `pyproject.toml`: `dependencies = []`. Say: "No packages yet. Core and the CLI only use the standard library."
3. Write `core.py` top-down:
   1. Imports: `sqlite3`, `os`, `dataclass`, `datetime`.
   2. `Item` dataclass (one sentence: "the dataclass writes `__init__` for us"), then `to_dict()`.
   3. `get_db_path()` and `connect()`.
   4. `init_db()`: the `CREATE TABLE IF NOT EXISTS`.
   5. `add_item()`: validation first, then the `INSERT ... VALUES (?, ?, ?, ?)`. Stop and talk about `?` placeholders vs f-strings (SQL injection).
   6. `list_items()`: the `SORTABLE_COLUMNS` whitelist. "Column names can't be `?` placeholders, so we check them against a list."
   7. `summary_by_category()`: `GROUP BY`.
4. Run `uv add --dev pytest` and show `pyproject.toml` again (demo hook: the new `[dependency-groups]` section and `uv.lock`).
5. Write two or three tests live (`test_add_item_returns_item`, `test_empty_name_is_rejected`), then `uv run pytest`. The finished tag has ten test functions.
6. Run `uv run python seed.py`, then open `items.db` in DB Browser for SQLite.

**Demo hooks**
- **DB Browser for SQLite:** open `items.db` → *Browse Data*. Then run `uv run python seed.py` again and click refresh. Show that `created_at` is plain text, and sort the column to show that ISO dates sort correctly.
- **`pyproject.toml` before/after** `uv add --dev pytest`.

**Likely errors**
- **`sqlite3.ProgrammingError: Incorrect number of bindings supplied`:** they wrote `(name)` instead of `(name,)`. Without the comma it's just a string in brackets, and SQLite treats each letter as a value. A one-item tuple needs the trailing comma.
- **`ModuleNotFoundError: No module named 'pytest'`** (or `fastapi`, etc.):
  - They ran `python ...` instead of `uv run python ...`. Plain `python3` on a Mac is the system 3.9, with none of our packages.
  - Or they forgot to `uv add` the package. The fix is `uv add <package>`, never `pip install`.
- **Tests can't `import core`:** check `[tool.pytest.ini_options] pythonpath = ["."]` in `pyproject.toml`.
- **Table missing:** every core function calls `init_db()` first, so this only happens if a student removes that call.

---

## Stage 2: CLI (~15 min) → tag `stage-2-cli`

**Goal:** the first interface. All `input()` and `print()` live here, none in core.

**Live-coding order**
1. `import core`, then `main()` with a `while True:` menu and `if/elif` choices. Run it right away with `uv run python cli.py` (only Quit works yet).
2. `add_menu()`: `input()` three times, call `core.add_item(...)`, wrap it in `try/except ValueError` and print the message.
3. `show_items()` + `list_menu()`: ask for the sort field and direction.
4. `summary_menu()`.
5. Point out that the CLI has no SQL in it at all.

**Likely errors**
- **Amount is text:** `input()` always returns a string. Core does `float(amount)`, so `"4.25"` works and `"abc"` gives a friendly `ValueError`.
- **Infinite loop with no way out:** forgot `break` on Quit. Press Ctrl+C.

---

## Stage 3: HTTP primer + uv primer + FastAPI (~55 min) → tag `stage-3-web`

**Goal:** the same core, served over HTTP. Students see JSON go in and out.

**Primer (~15 min, slides):**
- Request/response, methods (GET/POST), URLs and query strings, status codes (200, 201, 400, 422), JSON.
- uv primer: `uv add` updates `pyproject.toml` + `uv.lock` + `.venv` in one go, and `uv run` uses that `.venv`.

**Live-coding order**
1. `uv add "fastapi[standard]"` (keep the quotes; zsh treats `[ ]` specially). Show the `pyproject.toml` diff, then scroll `uv.lock` to show how many packages came with it. `[standard]` brings uvicorn (the server) and python-multipart (needed for HTML forms).
2. Start with the smallest possible app:
   ```python
   from fastapi import FastAPI
   import core

   app = FastAPI()

   @app.get("/items")
   def read_items():
       return core.list_items()
   ```
   Run `uv run uvicorn web:app --reload`, then open <http://127.0.0.1:8000/items>. FastAPI turns the dataclasses into JSON automatically.
3. Open <http://127.0.0.1:8000/docs> and click *Try it out* (demo hook).
4. Add the `sort_by` and `descending` query parameters, then try `/items?sort_by=amount&descending=false`.
5. Add `try/except ValueError` → `HTTPException(status_code=400, ...)`, then try `/items?sort_by=password`.
6. `GET /summary`.
7. `NewItem(BaseModel)` + `POST /items`. Test it from `/docs`:
   - Send `amount: 0` to get core's 400 message.
   - Send `amount: "abc"` to get Pydantic's 422 before core even runs.
8. `GET /` with `render_page()` (an f-string of HTML), then `POST /add` with `Form()` and the 303 redirect.
   - Mention `html.escape`: try adding an item named `<b>hi</b>`.
   - Note: FastAPI's docs prefer `Annotated[str, Form()]`. We use the simpler `name: str = Form()`, which is still fully supported.

**Demo hooks**
- **FastAPI `/docs`:** the auto-generated, clickable docs. Point out that we wrote zero documentation code.
- **Browser Network tab** (DevTools → Network, then submit the form):
  - Show the `POST /add` (form data), the `303` redirect, and the `GET /` that follows.
  - Then open `/items` and show the JSON response and its `content-type`.

**Likely errors**
- **`SQLite objects created in a thread can only be used in that same thread`:**
  - Cause: a student opened ONE connection at the top of the file and reused it. FastAPI runs plain `def` routes in a pool of worker threads.
  - Fix: open a new connection inside each function, as `core.connect()` does.
  - Avoid `check_same_thread=False` here; it hides the issue.
- **`Error loading ASGI app. Could not import module "web"`:** they ran uvicorn from the wrong folder, or named the file differently. The format is `filename:variable`, so it's `web:app`.
- **`Form data requires "python-multipart" to be installed`:** they ran `uv add fastapi` without `[standard]`. Fix: `uv add python-multipart`.
- **`zsh: no matches found: fastapi[standard]`:** missing quotes.
- **Port in use:** another uvicorn is still running. Press Ctrl+C in that terminal, or add `--port 8001`.

---

## Stage 4: Toga desktop (~40 min) → tag `stage-4-desktop`

**Goal:** an event-driven GUI. The handler calls core, then refreshes the table.

**Live-coding order**
1. `uv add toga`. Show `pyproject.toml`; on a Mac it pulls in `toga-cocoa`.
2. The skeleton: `build(app)` returns a `toga.Box`, `main()` returns `toga.App("Expense Tracker", "org.tech901.expensetracker", startup=build)`, and the file ends with `main().main_loop()`. Run it to get an empty window.
3. Add the three inputs and the button in a ROW box, then the `items_table` (`toga.Table(columns=[...])`). Run it.
4. Write `refresh()`: `items_table.data = [ (tuple per item) ]`. Call it once at the end of `build()`.
5. Write `add_clicked(button)` and wire it up with `on_press=add_clicked`.
6. Add the totals table and update it in `refresh()`.

**Teaching points**
- `toga.NumberInput.value` is a `Decimal`, or `None` when the box is empty. We check for `None`, then call `float(...)` before passing it to core.
- Toga 0.5 uses `margin` (older tutorials say `padding`) and `columns=` (older tutorials say `headings=`, which is now deprecated).
- Errors show in a Label. Toga 0.5's dialog boxes are `async`, which we're avoiding.

**Likely errors**
- **`command=add()` vs `command=add`:** in Toga it's `on_press=add_clicked`, not `on_press=add_clicked()`. With the brackets, Python calls the function *immediately* while building the window, and passes its return value (`None`) as the handler.
  - Symptom: the add runs once at startup (or crashes), then the button does nothing.
- **`TypeError: add_clicked() takes 0 positional arguments but 1 was given`:** Toga passes the widget that was clicked. The handler needs one parameter: `def add_clicked(button):`.
- **"Amount must be a number, not None":** the amount box was empty, so `.value` was `None`. Check for `None` first, and pass `float(amount_input.value)` to core.
- **Toga system dependencies:**
  - macOS: `uv add toga` was all this Mac needed.
  - Linux (Ubuntu 24.04+ / Debian 13+) needs, before `uv add toga`:
    `sudo apt install git build-essential pkg-config python3-dev libgirepository-2.0-dev libcairo2-dev gir1.2-gtk-3.0 libcanberra-gtk3-module`.
    Ubuntu 22.04 / Debian 12 are not supported by current Toga.
  - Windows: not tested here. See Toga's docs if it fails.
- **Window doesn't appear on a Mac:** it may have opened behind VS Code. Check the Dock or press Cmd+Tab.

**About `briefcase dev`:** not used in this repo. Briefcase 0.4.7 needs a `[tool.briefcase]` section, a license file, and the app as a *package folder* (`desktop/` with `__main__.py`), not a single `desktop.py`. That would change the simple flat layout, so we run Toga directly with `uv run python desktop.py`. Mention Briefcase as "how you'd turn this into a real `.app` or installer later".

---

## Stage 5: Streamlit + wrap-up (~15 min) → tag `stage-5-streamlit`

**Goal:** a completely different model. No event loop, no handlers; the script just reruns.

**Live-coding order**
1. `uv add streamlit`. It's big: pandas, pyarrow and altair come with it. Show `uv.lock` growing.
2. Type `st.title(...)` and the `st.table([item.to_dict() for item in core.list_items()])` line. Run `uv run streamlit run app.py`.
3. Add the `st.form` with inputs and `st.form_submit_button`, then `if submitted:` → `core.add_item`.
4. Add `st.bar_chart(summary, x="category", y="total")`.
5. Wrap-up: show the four interfaces side by side. `core.py` didn't change once after Stage 1.

**Likely errors**
- **The Streamlit rerun surprise:**
  - Every click reruns the whole file from the top, so a normal variable like `count = 0` resets every time. That's why our data lives in SQLite.
  - For in-memory state, Streamlit has `st.session_state` (mention it; don't teach it today).
  - Without `st.form`, the script would rerun on every keystroke.
- **`streamlit: command not found`:** use `uv run streamlit run app.py`.
- **`python app.py` shows warnings and nothing happens:** Streamlit apps run with `streamlit run`, not `python`.
- **Watchdog tip in the terminal** (`pip install watchdog`): harmless; it only speeds up auto-reload. If you want it, run `uv add --dev watchdog`, never pip.
- **Stuck at "Welcome to Streamlit! ... Email:"** on a first run: this repo's `.streamlit/config.toml` sets `showEmailPrompt = false` and `gatherUsageStats = false` to prevent it. If a student's own project hits it, they can press Enter to skip it, or copy that file.
- **"Help agents write better Streamlit apps?" message:** just an ad in the startup output; ignore it.
- **New `.agents/` and `.claude/` folders appear:** Streamlit 1.68 offers to install an "agent skill" when it detects an AI coding tool on the machine, and creates symlinks into `.venv`. They're harmless and git-ignored on `main`; delete them if you like.

---

## Snippets on slides vs. real code

The slides show simplified snippets. The function names match, but the real calls take more arguments:

| Slide snippet | Real code |
|---|---|
| `core.add_item(name.value)` (Toga) | `core.add_item(name_input.value, float(amount_input.value), category_input.value or "Uncategorized")` |
| `core.list_items()` | `core.list_items(sort_by="created_at", descending=True)` (both have defaults) |
| `core.add_item(name, amount)` (CLI) | `core.add_item(name, amount, category or "Uncategorized")` |
