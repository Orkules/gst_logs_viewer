# Web (Flask UI)

This folder contains only the Flask app and templates. All log parsing and indexing are in **`core/`** at project root.

**How to run:** see the main **`README.md`** at project root. Standard run from root:

```bash
pip install -r requirements.txt
python main.py
```

To run the app module directly from root: `python web/app.py` (after installing dependencies from root `requirements.txt`).

## What’s here

- **`app.py`** — Flask routes; calls `core` for list/load/lines/base_time.
- **`templates/index.html`** — Single-page UI (file list, filters, table, pagination).
- **`requirements.txt`** — Optional; mirrors root (Flask). Use root when running via `main.py`.