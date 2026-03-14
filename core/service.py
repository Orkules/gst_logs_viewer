# -*- coding: utf-8 -*-
"""High-level log viewer API: path resolution, log cache, filtering, row building. No Flask/HTTP."""

import os
import re

from core.parser import LogFile, DebugLevel, time_args, time_diff_args, parse_time, SECOND


# In-memory state (per process)
_log_cache = {}
_base_times = {}
_search_cache = {}
_search_cache_order = []
_SEARCH_CACHE_MAX = 64


def norm_path(raw_path, project_root, log_files_dir):
    """Resolve raw path (absolute, relative to log dir, or relative to project) to absolute path, or None if invalid."""
    if not raw_path or not raw_path.strip():
        return None
    p = raw_path.strip()
    if os.path.isabs(p):
        return os.path.normpath(os.path.abspath(p))
    if os.path.sep not in p and (os.path.altsep or "") not in p:
        p = os.path.join(log_files_dir, p)
    else:
        p = os.path.join(project_root, p)
    return os.path.normpath(os.path.abspath(p))


def list_log_files(log_files_dir):
    """Return list of {name, path} for each file in log_files_dir. Paths are absolute."""
    if not os.path.isdir(log_files_dir):
        return []
    files = []
    for name in sorted(os.listdir(log_files_dir)):
        path = os.path.join(log_files_dir, name)
        if os.path.isfile(path):
            files.append({"name": name, "path": os.path.normpath(os.path.abspath(path))})
    return files


def load_log(path, project_root, log_files_dir):
    """
    Load and index the log file at path. Path must be already normalized (e.g. from norm_path).
    Returns dict: ok, path, total, levels, categories, objects; or ok=False, error=...
    Clears search cache for this path.
    """
    path = norm_path(path, project_root, log_files_dir) if not os.path.isabs(path or "") else path
    if not path or not os.path.isfile(path):
        return {"ok": False, "error": "File not found"}
    _clear_search_cache_for_path(path)
    try:
        log = LogFile(path)
        _log_cache[path] = log
        return {
            "ok": True,
            "path": path,
            "total": len(log),
            "levels": log.level_names,
            "categories": log.category_names,
            "objects": sorted(log.object_names),
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}


def _clear_search_cache_for_path(path):
    global _search_cache, _search_cache_order
    to_del = [k for k in _search_cache if k[0] == path]
    for k in to_del:
        _search_cache.pop(k, None)
        if k in _search_cache_order:
            _search_cache_order.remove(k)


def _get_filtered_indices(path, log, level, category, thread, obj, function, filename, search):
    """Return indices passing all filters. Uses log index for non-search; filters by message and caches when search is set."""
    base = log.get_filtered_indices(level=level, category=category, thread=thread, object_name=obj, function=function, filename=filename)
    if not search:
        return base
    key = (path, level or "", category or "", thread, obj or "", function or "", filename or "", search or "")
    if key not in _search_cache:
        search_bytes = search.encode("utf8")
        indices = []
        for i in base:
            line = log.get_line(i)
            msg = line[9]
            if isinstance(msg, str):
                msg = msg.encode("utf8", errors="replace")
            if search_bytes in msg:
                indices.append(i)
        while len(_search_cache) >= _SEARCH_CACHE_MAX and _search_cache_order:
            old_key = _search_cache_order.pop(0)
            _search_cache.pop(old_key, None)
        _search_cache[key] = indices
        _search_cache_order.append(key)
    else:
        _search_cache_order.remove(key)
        _search_cache_order.append(key)
    return _search_cache[key]


def _row_to_dict(log, index, base_time=None):
    line = log.get_line(index)
    ts = line[0]
    time_str = time_diff_args(ts - base_time) if base_time else time_args(ts)[2:]
    level = line[3]
    level_name = level.name if isinstance(level, DebugLevel) else str(level)
    return {
        "time": time_str,
        "pid": line[1],
        "thread": "0x%07x" % line[2],
        "level": level_name,
        "category": line[4] or "",
        "filename": line[5] or "",
        "line": line[6],
        "function": line[7] or "",
        "object": line[8] or "",
        "message": line[9] if isinstance(line[9], str) else (line[9].decode("utf8", errors="replace") if line[9] else ""),
    }


def get_log(path, project_root, log_files_dir):
    """Return cached LogFile for path, or None if not loaded or invalid."""
    path = norm_path(path, project_root, log_files_dir) if path and not os.path.isabs(path) else path
    if not path or not os.path.isfile(path):
        return None
    return _log_cache.get(path)


def get_lines(path, project_root, log_files_dir, page=1, per_page=100,
              level=None, category=None, thread=None, object_name=None, function=None, filename=None, search=None, base_time=None):
    """
    Return one page of log rows for the given path and filters.
    Returns dict: ok, rows, total, page, per_page; or ok=False, error=...
    """
    path = norm_path(path, project_root, log_files_dir) if path and not os.path.isabs(path) else path
    log = _log_cache.get(path)
    if not log:
        return {"ok": False, "error": "Log not loaded"}
    if base_time is None:
        base_time = _base_times.get(path)
    page = max(1, page)
    per_page = max(1, min(500, per_page))
    filtered = _get_filtered_indices(path, log, level, category, thread, object_name, function, filename, search)
    total = len(filtered)
    start = (page - 1) * per_page
    indices = filtered[start : start + per_page]
    rows = [_row_to_dict(log, i, base_time) for i in indices]
    return {"ok": True, "rows": rows, "total": total, "page": page, "per_page": per_page}


def set_base_time(path, project_root, log_files_dir, line_index):
    """Set base time for path from the timestamp of the line at line_index. Returns ok, base_time or ok=False."""
    path = norm_path(path, project_root, log_files_dir) if path and not os.path.isabs(path) else path
    log = _log_cache.get(path)
    if not log or line_index is None or line_index < 0 or line_index >= len(log):
        return {"ok": False}
    line = log.get_line(line_index)
    _base_times[path] = line[0]
    return {"ok": True, "base_time": line[0]}


# Queue graph: parse "+ sink" messages (sink +0:00:03.666666630, src +0:00:03.633333297)
_SINK_SRC_RE = re.compile(r"sink\s*\+?(\d+:\d\d:\d\d\.\d+).*?src\s*\+?(\d+:\d\d:\d\d\.\d+)")


def _parse_time_arg(st):
    """Parse start/end time: decimal seconds (e.g. 9, 11.5, 75.06) or H:MM:SS.nnnnnnnnn. Returns ns or None."""
    if not st or not isinstance(st, str):
        return None
    st = st.strip().lstrip("+")
    if not st:
        return None
    if ":" in st:
        try:
            return parse_time(st)
        except (ValueError, TypeError):
            return None
    try:
        sec = float(st)
        return int(round(sec * SECOND))
    except (ValueError, TypeError):
        return None


def _parse_sink_src_message(msg):
    """Parse message like 'sink +0:00:03.666666630, src +0:00:03.633333297'. Returns (sink_sec, src_sec) or None."""
    if not msg or not isinstance(msg, str):
        return None
    m = _SINK_SRC_RE.search(msg)
    if not m:
        return None
    try:
        sink_ns = parse_time(m.group(1).strip().lstrip("+"))
        src_ns = parse_time(m.group(2).strip().lstrip("+"))
        return (sink_ns / float(SECOND), src_ns / float(SECOND))
    except (ValueError, IndexError):
        return None


def get_queue_graph_data(path, project_root, log_files_dir, object_name, start_time_ns=None, end_time_ns=None, start_time_str=None, end_time_str=None):
    """
    Filter lines: level=LOG, category=queue, object=object_name, message contains "sink +".
    Parse each message for sink/src times. Optional time range: start_time_ns/end_time_ns (int) or start_time_str/end_time_str.
    start_time_str/end_time_str: decimal seconds (e.g. "9", "11.5", "75.06") or H:MM:SS.nnnnnnnnn.
    Returns dict: ok, points=[{system_time_sec, sink_time_sec, src_time_sec, queue_delay_ms}, ...]; or ok=False, error=...
    """
    path = norm_path(path, project_root, log_files_dir) if path and not os.path.isabs(path) else path
    log = _log_cache.get(path)
    if not log:
        return {"ok": False, "error": "Log not loaded"}
    if not object_name or not object_name.strip():
        return {"ok": False, "error": "Object is required"}
    object_name = object_name.strip()
    if start_time_ns is None and start_time_str:
        start_time_ns = _parse_time_arg(start_time_str)
    if end_time_ns is None and end_time_str:
        end_time_ns = _parse_time_arg(end_time_str)
    base = log.get_filtered_indices(level="LOG", category="queue", object_name=object_name)
    points = []
    for i in base:
        line = log.get_line(i)
        system_time_ns = line[0]
        if start_time_ns is not None and system_time_ns < start_time_ns:
            continue
        if end_time_ns is not None and system_time_ns > end_time_ns:
            continue
        msg = line[9]
        if isinstance(msg, bytes):
            msg = msg.decode("utf8", errors="replace")
        if "sink +" not in (msg or ""):
            continue
        parsed = _parse_sink_src_message(msg)
        if not parsed:
            continue
        sink_sec, src_sec = parsed
        system_time_sec = system_time_ns / float(SECOND)
        queue_delay_ms = (sink_sec - src_sec) * 1000.0
        points.append({
            "system_time_sec": round(system_time_sec, 6),
            "sink_time_sec": round(sink_sec, 6),
            "src_time_sec": round(src_sec, 6),
            "queue_delay_ms": round(queue_delay_ms, 3),
        })
    return {"ok": True, "points": points}


def get_queue_objects(path, project_root, log_files_dir):
    """
    Return object names that appear in lines with level=LOG and category=queue (for the queue graphs object dropdown).
    Returns dict: ok, objects=[...]; or ok=False, error=...
    """
    path = norm_path(path, project_root, log_files_dir) if path and not os.path.isabs(path) else path
    log = _log_cache.get(path)
    if not log:
        return {"ok": False, "error": "Log not loaded"}
    objects = log.get_unique_objects_for_filters(level="LOG", category="queue")
    return {"ok": True, "objects": objects}
