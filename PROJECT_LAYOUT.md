# Project layout

**Root:** project folder (e.g. `gst_logs_viewer/`). See **`README.md`** at root for how to run.

## Root

| What | Path |
|------|------|
| Main README | `README.md` |
| Entry point | `main.py` |
| Dependencies | `requirements.txt` |

## Core (log parsing and API — no web)

All log indexing, parsing, and filtering. No Flask/HTTP.

| What | Path |
|------|------|
| Parser (GStreamer log format) | `core/parser.py` |
| Service (load, filter, get lines) | `core/service.py` |
| Package | `core/__init__.py` |

## Web (UI only)

Flask app: routes call `core`, no log logic here.

| What | Path |
|------|------|
| App and routes | `web/app.py` |
| Templates | `web/templates/index.html` |
| Web README | `web/README.md` |

(Optional: `web/requirements.txt` — same as root; use root `requirements.txt` when running via `main.py`.)

## Other

| What | Path |
|------|------|
| Log files | `gst_log_files/` |
| Docs | `AGENT_INSTRUCTIONS.md`, `INSTALLATION_LOG.md`, `CAPABILITIES_SPEC.md` |

## Run

From project root: **`pip install -r requirements.txt`** then **`python main.py`**. Open http://127.0.0.1:5000/
