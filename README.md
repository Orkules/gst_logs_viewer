# GStreamer debug log viewer

Web UI to view and filter GStreamer debug logs (`gst_debug.log` style). Logs are indexed once on load; filtering and pagination use the in-memory index.

![Log viewer screenshot](assets/screenshot.png)

## Run

From the project root:

```bash
# Activate your venv if you use one
# Windows:  nenv\Scripts\activate
# Linux/macOS:  source nenv/bin/activate

pip install -r requirements.txt
python main.py
```

Then open **http://127.0.0.1:5000/**.

Put your log files in **`gst_log_files/`** (or pass a path via the UI). Select a file, click **Load**, then use Level / Category / Object filters and search in the message column.

## Project structure

| Part | Role |
|------|------|
| **`main.py`** | Entry point (run from root). |
| **`requirements.txt`** | Python dependencies (Flask). |
| **`core/`** | Log parsing, indexing, filtering — no web. |
| **`web/`** | Flask app and templates only; calls `core`. |
| **`gst_log_files/`** | Folder for log files. |

See **`PROJECT_LAYOUT.md`** for the full layout. **`CAPABILITIES_SPEC.md`** lists columns and features. **`AGENT_INSTRUCTIONS.md`** and **`INSTALLATION_LOG.md`** are for development and cleanup.
