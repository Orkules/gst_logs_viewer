# GStreamer debug log viewer (Flask)

Web UI to view and filter GStreamer debug logs. Log parsing and indexing are in the **core** package (project root); this folder contains only the Flask app and templates.

## Run

From **project root** (recommended; use the root `requirements.txt` and `main.py`):

```bash
# Activate your venv if you use one (e.g. nenv\Scripts\activate on Windows)
pip install -r requirements.txt
python main.py
```

Or run the Flask app directly:

```bash
# From project root
pip install -r requirements.txt
python web/app.py
```

Then open http://127.0.0.1:5000/

## Usage

1. Choose a log file from the dropdown (files in `gst_log_files/` at project root) and click **Load**.
2. The first load indexes the whole file (can take a while for very large logs).
3. Use **Level**, **Category**, **Object**, and **Search** to filter; changes apply immediately.
4. Scroll down to load more lines (pagination).

## Capabilities

- Columns: Time, Level, PID, Thread, Category, Code (file:line), Function, Object, Message
- Filter by: level, category, object; full-text search in message
- Pagination (100 lines per page, scroll to load more)
