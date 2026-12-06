# Expense Tracker Demo: One Core, Three Interfaces

A small expense tracker for the Tech901 Code 1.0 capstone kickoff.

The logic and the database live in **one** file, `core.py`. Then the *same* core is used
from three different interfaces (plus a bonus):

| Stage | Interface | File | Run it with |
|---|---|---|---|
| 1 | The core + tests | `core.py` | `uv run pytest` |
| 2 | Terminal | `cli.py` | `uv run python cli.py` |
| 3 | Web (FastAPI) | `web.py` | `uv run uvicorn web:app --reload` |
| 4 | Desktop (Toga) | `desktop.py` | `uv run python desktop.py` |
| 5 | Bonus: Streamlit | `app.py` | `uv run streamlit run app.py` |

**The one rule:** `core.py` never prints, reads input, draws, or serves. It only takes
values in and hands values back. That's why all the interfaces can share it.

## 1. Install uv (once per computer)

[uv](https://docs.astral.sh/uv/) installs Python, creates the project's environment, and installs packages.

macOS with Homebrew:

```bash
brew install uv
```

Or use the official installer (macOS/Linux):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Check it worked with `uv --version`. You do **not** need to install Python yourself; uv downloads the right version.

## 2. Set up the project (once per clone)

```bash
cd tech901-code-capstone-examples   # or whatever you named the folder
uv sync
```

`uv sync` reads `pyproject.toml` and `uv.lock`, downloads Python if needed, and creates `.venv` with every package.

Optional: put some sample data in the database (creates `items.db`):

```bash
uv run python seed.py
```

## 3. Run each stage

Always start commands with `uv run`. It runs them inside the project's `.venv`.

- **Tests:** `uv run pytest`
- **Terminal:** `uv run python cli.py`
- **Web:** `uv run uvicorn web:app --reload`, then open <http://127.0.0.1:8000> and <http://127.0.0.1:8000/docs>. Press Ctrl+C to stop.
- **Desktop:** `uv run python desktop.py`
- **Streamlit:** `uv run streamlit run app.py`. Your browser opens <http://localhost:8501>. Press Ctrl+C to stop.

All of them share the same `items.db`. Add something in one, then see it in another!
To use a different database file, set `ITEMS_DB`, for example `ITEMS_DB=test.db uv run python cli.py`.

## 4. Jump to a stage

Each stage is saved as a git tag. At an early tag, the files for later stages are still TODO stubs:
`stage-0-skeleton`, `stage-1-core`, `stage-2-cli`, `stage-3-web`, `stage-4-desktop`, `stage-5-streamlit`.

```bash
git checkout stage-3-web
uv sync
```

`uv sync` makes `.venv` match that stage's packages exactly. Go back to the finished version with `git checkout main` and `uv sync`.

## File map

```
core.py            the logic + SQLite database (no print, no input!)
seed.py            adds sample rows to items.db
cli.py             interface 1: terminal menu (input/print)
web.py             interface 2: FastAPI JSON API + a simple HTML page
desktop.py         interface 3: Toga desktop window
app.py             bonus: Streamlit data app
tests/test_core.py pytest tests for core.py
.streamlit/        Streamlit settings (skip the first-run email prompt)
pyproject.toml     project settings and the list of packages we depend on
uv.lock            exact versions of every package (written by uv)
.python-version    which Python version uv should use
INSTRUCTOR.md      teaching notes: timing, live-coding order, common errors
extras/            optional extra demo (pygame event loop)
```

## What are pyproject.toml, uv.lock and .venv?

- **`pyproject.toml`** is the project's "shopping list": its name, Python version, and the packages it needs. You edit it with `uv add`.
- **`uv.lock`** is the "receipt": the *exact* version of every package (and their packages), so everyone gets the same thing.
- **`.venv`** is the "pantry": a folder with Python and the installed packages, just for this project. uv builds it from the lock file.
- Commit the first two to git; never commit `.venv`, because anyone can rebuild it with `uv sync`.


## Optional extra: pygame event loop

`extras/pygame_loop.py` shows a game-style event loop (move a square with the arrow keys).
pygame is in an optional dependency group, so plain `uv sync` skips it. Install it explicitly:

```bash
uv sync --group extras
uv run python extras/pygame_loop.py
```
