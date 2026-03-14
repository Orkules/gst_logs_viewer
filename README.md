# GStreamer debug log viewer

Web UI to view and filter GStreamer debug logs (`gst_debug.log` style). Logs are indexed once on load; filtering and pagination use the in-memory index.

**Features:**
- **Analyze Logs** — Browse and filter log lines by level, category, object, and message search; infinite scroll.
- **Queue Graphs** — Analyze delay in queues: media flow (incoming vs outgoing) and queue delay (ms) over time, with optional time range (e.g. seconds 9–12) and per-queue object selection.

![Log viewer screenshot](assets/screenshot.png)

![Queue Graphs — media flow and queue delay](assets/Screenshot_graphs.png)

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

Put your log files in **`gst_log_files/`** (or pass a path via the UI). Select a file, click **Load**. On **Analyze Logs**, use Level / Category / Object filters and search in the message column. On **Queue Graphs**, choose a queue object and optionally set start/end time in seconds (e.g. `9` and `12`) to focus on a time range.

## Project structure

| Part | Role |
|------|------|
| **`main.py`** | Entry point (run from root). |
| **`requirements.txt`** | Python dependencies (Flask). |
| **`core/`** | Log parsing, indexing, filtering — no web. |
| **`web/`** | Flask app and templates only; calls `core`. |
| **`gst_log_files/`** | Folder for log files. |

See **`PROJECT_LAYOUT.md`** for the full layout. **`CAPABILITIES_SPEC.md`** lists columns and features. **`AGENT_INSTRUCTIONS.md`** and **`INSTALLATION_LOG.md`** are for development and cleanup.
