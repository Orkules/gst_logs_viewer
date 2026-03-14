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
| Service (load, filter, get lines, queue graph data, queue objects) | `core/service.py` |
| Package | `core/__init__.py` |

Service includes: `get_lines`, `set_base_time`, `get_queue_graph_data` (sink/src parsing, optional time range in seconds), `get_queue_objects`.

## Web (UI only)

Flask app: routes call `core`, no log logic here. Main UI is a **single page with two tabs**: **Analyze Logs** (table + filters) and **Queue Graphs** (object selector, optional start/end time in seconds, media-flow and queue-delay charts).

| What | Path |
|------|------|
| App and routes | `web/app.py` |
| Main template (tabs: Analyze Logs, Queue Graphs) | `web/templates/index.html` |
| Standalone graphs page (optional) | `web/templates/graphs.html` |
| Web README | `web/README.md` |

**API routes:** `/api/log_files`, `/api/load`, `/api/lines`, `/api/set_base_time`, `/api/queue_objects`, `/api/queue_graph_data`. Page route `/graphs` renders `graphs.html` if you need a separate entry.

(Optional: `web/requirements.txt` — same as root; use root `requirements.txt` when running via `main.py`.)

## Other

| What | Path |
|------|------|
| Log files | `gst_log_files/` |
| Screenshots / assets | `assets/` (e.g. `screenshot.png`, `Screenshot_graphs.png`) |
| Docs | `AGENT_INSTRUCTIONS.md`, `INSTALLATION_LOG.md`, `CAPABILITIES_SPEC.md` |

## Run

From project root: **`pip install -r requirements.txt`** then **`python main.py`**. Open http://127.0.0.1:5000/
