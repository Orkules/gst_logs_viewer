# Project layout

**Root:** project folder (e.g. `gst_logs_viewer/`)

## Core (log parsing and API — no web)

All log indexing, parsing, and filtering live here. No Flask/HTTP.

| What | Path |
|------|------|
| Parser (GStreamer log format) | `core/parser.py` |
| Service (load, filter, get lines) | `core/service.py` |
| Package | `core/__init__.py` |

## Web (UI only)

Flask app: routes call `core` and render templates. No log logic.

| What | Path |
|------|------|
| App entry, routes | `web/app.py` |
| Dependencies | `web/requirements.txt` |
| Main page | `web/templates/index.html` |
| How to run | `web/README.md` |

## Other

| What | Path |
|------|------|
| **Entry point** | `main.py` (run from project root) |
| **Dependencies** | `requirements.txt` (root; for venv) |
| Log files folder | `gst_log_files/` |
| Docs / instructions | `AGENT_INSTRUCTIONS.md`, `INSTALLATION_LOG.md`, `CAPABILITIES_SPEC.md` |

## Run

From project root (with venv activated):

```bash
# If you use a venv (e.g. nenv): activate it first
# Windows:  nenv\Scripts\activate
# Linux/macOS:  source nenv/bin/activate

pip install -r requirements.txt
python main.py
```

Then open http://127.0.0.1:5000/

Alternative (without main.py): `python web/app.py` from root, or `cd web && pip install -r requirements.txt && python app.py` (requires `web/requirements.txt` or install from root first).
