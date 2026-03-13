# Gst-Debug-Viewer – Full capabilities (for reimplementation)

This lists everything the viewer divides/organizes and all capabilities, so a Flask (or other) UI can match it.

---

## 1. Parsed fields (columns) – from each log line

From `Data.py` regex and `GUI/models.py` / `GUI/columns.py`. Each log line is split into:

| Column ID       | Name     | Type   | Description |
|-----------------|----------|--------|-------------|
| `COL_TIME`      | Time     | uint64 | Timestamp (nanoseconds, like Gst.SECOND). Display: `H:MM:SS.nnnnnnnnn` or relative `±MM:SS.nnnnnnnnn` |
| `COL_PID`       | PID      | int    | Process ID |
| `COL_THREAD`    | Thread   | uint64 | Thread id (hex, e.g. 0x8165430) |
| `COL_LEVEL`     | Level    | object | Debug level (see below) |
| `COL_CATEGORY`  | Category | str    | Log category (e.g. GST_REFCOUNTING, flacdec) |
| `COL_FILENAME`  | Filename | str    | Source file (e.g. gstelement.c) |
| `COL_LINE_NUMBER` | Line   | int    | Line number in file |
| `COL_FUNCTION`  | Function | str    | Function name |
| `COL_OBJECT`    | Object   | str    | GstObject name if any (e.g. `<pipeline0>`) |
| `COL_MESSAGE`   | Message  | str    | Raw message text (bytes in model; decode utf-8 with errors=replace) |

**Code** column in the UI is derived: `COL_FILENAME:COL_LINE_NUMBER`.

**Debug levels** (from `Data.py`):  
`NONE`, `ERROR`, `WARN`, `FIXME`, `INFO`, `DEBUG`, `LOG`, `TRACE`, `MEMDUMP` (ordered by severity; comparison is numeric).

---

## 2. Filters (right-click / context menu on a row)

From `GUI/filters.py` and `GUI/window.py`. Each filter can be “hide X” or “show only X”.

| Filter type   | Hide                      | Show only                 | Extra |
|---------------|---------------------------|---------------------------|-------|
| **Log level** | Hide this level           | Show only this level      | —     |
| **Log level** | Hide this level and above | —                         | Uses level ordering (e.g. hide INFO and above) |
| **Category**  | Hide this category        | Show only this category   | —     |
| **Thread**    | Hide this thread          | Show only this thread     | —     |
| **Object**    | Hide this object          | Show only this object     | —     |
| **Function**  | Hide this function        | Show only this function   | —     |
| **Filename**  | Hide this filename        | Show only this filename   | —     |

Filters are **composable**: multiple filters can be active; a row is shown only if it passes all of them.

**Range filters (by line index):**

| Action              | Effect |
|---------------------|--------|
| Hide lines before this point | Hide all rows with line index &lt; selected row (in current filtered view). |
| Hide lines after this point  | Hide all rows with line index &gt; selected row. |
| Show hidden lines            | Clear the “hide before/after” range so all lines are visible again (other filters stay). |

Implementation note: “before/after” work on the **filtered** model’s line indices; they set a range `[start_index, stop_index)` on a range filter that sits on top of the level/category/thread/object/function/filename filters.

---

## 3. Base time

| Action        | Effect |
|---------------|--------|
| Set base time | Take the selected row’s timestamp as time 0. Time column then shows **relative** time: `±MM:SS.nnnnnnnnn` (e.g. `+00:01.234567890`). |

So you get both “absolute” time (from start of log) and “relative to chosen event” time.

---

## 4. Search (FindBar plugin)

From `Plugins/FindBar.py` and `SearchOperation`:

- **Full-text search** in **message** column only (`COL_MESSAGE`).
- **Case-sensitive** substring match (bytes/string).
- **Forward**: from current/start position to end of log; **Backward**: from current/start to beginning.
- **Next / Previous** result: jump to next/previous matching line.
- **Highlight**: matching substring in the message cell (ranges for highlighting).
- Search can be **async** (dispatcher) so UI doesn’t freeze on huge logs; for a web app you’d use pagination or a background task instead.

So the “category” the viewer uses for search is: **message text only**; no separate “search by level/category/…” in FindBar (those are filters above).

---

## 5. Timeline (optional for “all capabilities”)

- **Horizontal timeline**: time on X, one row per “bucket” (or similar), colored by **level** (stacked/cumulative by level).
- **Vertical timeline**: time on Y, colored by **thread** (each thread a color).
- **Position marker**: current selected row’s time shown on the timeline; can drag to scrub.
- **Density / histogram**: message density over time.

If you only care about “all categories and filters and search”, you can skip the timeline and still have full “division” of the log (columns + filters + base time + search). If you want “all capabilities” including visuals, the timeline uses the same data (time, level, thread) plus optional level-distribution sentinel.

---

## 6. Summary checklist for a Flask (or any) UI

To match the viewer’s **division and capabilities** (not the exact GTK UI):

1. **Columns**: Time, Level, PID, Thread, Category, Code (file:line), Function, Object, Message.
2. **Levels**: NONE, ERROR, WARN, FIXME, INFO, DEBUG, LOG, TRACE, MEMDUMP (with ordering).
3. **Filters**:  
   - By level: hide this level / show only this level / hide this level and above.  
   - By category, thread, object, function, filename: hide / show only.  
   - By range: hide before line, hide after line, show hidden lines.
4. **Base time**: optional relative time display from a selected row.
5. **Search**: full-text in message, next/previous, optional highlight.
6. **Optional**: timeline by time + level and/or thread; position marker.

Parsing stays in `Data.py` (and the regex); the above is the full set of “categories” and capabilities the viewer exposes.
