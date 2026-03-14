# -*- coding: utf-8 -*-
"""Flask web layer: routes only, all log logic in core."""

import os
import sys
import logging
from flask import Flask, request, jsonify, render_template

# Ensure project root is on path so "core" is importable (run from project root or web/)
_web_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.abspath(os.path.join(_web_dir, ".."))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from core import (
    norm_path,
    list_log_files,
    load_log,
    get_log,
    get_lines,
    set_base_time,
    get_queue_graph_data,
    get_queue_objects,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024 * 1024  # 1GB for uploads

PROJECT_ROOT = _project_root
LOG_FILES_DIR = os.path.join(PROJECT_ROOT, "gst_log_files")
logger.info("PROJECT_ROOT=%s LOG_FILES_DIR=%s exists=%s", PROJECT_ROOT, LOG_FILES_DIR, os.path.isdir(LOG_FILES_DIR))


def _norm(p):
    return norm_path(p, PROJECT_ROOT, LOG_FILES_DIR)


@app.route("/api/log_files")
def api_log_files():
    data = list_log_files(LOG_FILES_DIR)
    logger.info("api_log_files: returning %d files", len(data))
    return jsonify({"ok": True, "files": data})


@app.route("/")
def index():
    default_log = os.environ.get("GST_LOG_VIEWER_DEFAULT_PATH", "").strip()
    if not default_log:
        default_log = os.path.join(LOG_FILES_DIR, "gst_debug.log")
    default_log = _norm(default_log) or ""
    return render_template("index.html", default_log=default_log)


@app.route("/api/load", methods=["POST"])
def api_load():
    raw = request.form.get("path", "").strip() or (request.json.get("path", "") if request.is_json else "")
    logger.info("api_load: raw path %r", raw)
    path = _norm(raw)
    if not path or not os.path.isfile(path):
        logger.warning("api_load: file not found. raw=%r path=%r", raw, path)
        return jsonify({"ok": False, "error": "File not found"}), 400
    result = load_log(path, PROJECT_ROOT, LOG_FILES_DIR)
    if not result.get("ok"):
        return jsonify({"ok": False, "error": result.get("error", "unknown")}), 500
    return jsonify(result)


@app.route("/api/lines")
def api_lines():
    path = _norm(request.args.get("path", "").strip())
    if not path or not get_log(path, PROJECT_ROOT, LOG_FILES_DIR):
        return jsonify({"ok": False, "error": "Log not loaded"}), 400
    page = max(1, int(request.args.get("page", 1)))
    per_page = max(1, min(500, int(request.args.get("per_page", 100))))
    level = request.args.get("level", "").strip() or None
    category = request.args.get("category", "").strip() or None
    thread = request.args.get("thread", "").strip()
    thread = int(thread, 16) if thread else None
    obj = request.args.get("object", "").strip() or None
    function = request.args.get("function", "").strip() or None
    filename = request.args.get("filename", "").strip() or None
    search = request.args.get("search", "").strip() or None
    base_time = request.args.get("base_time")
    if base_time:
        try:
            base_time = int(base_time)
        except ValueError:
            base_time = None
    result = get_lines(
        path, PROJECT_ROOT, LOG_FILES_DIR,
        page=page, per_page=per_page,
        level=level, category=category, thread=thread, object_name=obj,
        function=function, filename=filename, search=search, base_time=base_time,
    )
    if not result.get("ok"):
        return jsonify(result), 400
    return jsonify(result)


@app.route("/api/set_base_time", methods=["POST"])
def api_set_base_time():
    path = _norm(request.json.get("path", ""))
    line_index = request.json.get("line_index")
    result = set_base_time(path, PROJECT_ROOT, LOG_FILES_DIR, line_index)
    if not result.get("ok"):
        return jsonify({"ok": False}), 400
    return jsonify(result)


@app.route("/graphs")
def graphs_page():
    return render_template("graphs.html")


@app.route("/api/queue_objects")
def api_queue_objects():
    """Return objects that appear in lines with level=LOG, category=queue (for graphs page dropdown)."""
    path = _norm(request.args.get("path", "").strip())
    if not path or not get_log(path, PROJECT_ROOT, LOG_FILES_DIR):
        return jsonify({"ok": False, "error": "Log not loaded"}), 400
    result = get_queue_objects(path, PROJECT_ROOT, LOG_FILES_DIR)
    if not result.get("ok"):
        return jsonify(result), 400
    return jsonify(result)


@app.route("/api/queue_graph_data")
def api_queue_graph_data():
    path = _norm(request.args.get("path", "").strip())
    if not path or not get_log(path, PROJECT_ROOT, LOG_FILES_DIR):
        return jsonify({"ok": False, "error": "Log not loaded"}), 400
    object_name = request.args.get("object", "").strip() or None
    start_time_str = request.args.get("start_time", "").strip() or None
    end_time_str = request.args.get("end_time", "").strip() or None
    result = get_queue_graph_data(
        path, PROJECT_ROOT, LOG_FILES_DIR,
        object_name=object_name,
        start_time_str=start_time_str,
        end_time_str=end_time_str,
    )
    if not result.get("ok"):
        return jsonify(result), 400
    return jsonify(result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
