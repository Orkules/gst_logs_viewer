# -*- coding: utf-8 -*-
"""
Run the log viewer from project root:

  python main.py

Optional: set default log file via GST_LOG_VIEWER_DEFAULT_PATH or edit LOG_PATH below.
"""
import os

# Default log file (used only if GST_LOG_VIEWER_DEFAULT_PATH is not set)
LOG_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "gst_log_files", "gst_debug.log"))

if not os.environ.get("GST_LOG_VIEWER_DEFAULT_PATH"):
    os.environ["GST_LOG_VIEWER_DEFAULT_PATH"] = LOG_PATH

from web.app import app

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
