import os
import json
import sqlite3
import uuid
import mimetypes
from datetime import date, timedelta, datetime

from flask import Flask, jsonify, request, send_from_directory, abort

ROOT = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(ROOT, "frontend", "dist")
DB_PATH = os.path.join(ROOT, "tasks.db")
UPLOADS = os.path.join(ROOT, "uploads")

app = Flask(__name__, static_folder=None)


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    os.makedirs(UPLOADS, exist_ok=True)
    conn = get_db()
    conn.execute(
        """CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            text TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0,
            priority TEXT NOT NULL DEFAULT 'medium',
            time TEXT,
            task_date TEXT NOT NULL,
            created_at TEXT NOT NULL,
            voice_path TEXT,
            description TEXT
        )"""
    )
    cols = [r[1] for r in conn.execute("PRAGMA table_info(tasks)").fetchall()]
    if "voice_path" not in cols:
        conn.execute("ALTER TABLE tasks ADD COLUMN voice_path TEXT")
    if "description" not in cols:
        conn.execute("ALTER TABLE tasks ADD COLUMN description TEXT")
    conn.execute(
        """CREATE TABLE IF NOT EXISTS voices (
            id TEXT PRIMARY KEY,
            task_id TEXT NOT NULL,
            file_path TEXT NOT NULL,
            description TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(task_id) REFERENCES tasks(id) ON DELETE CASCADE
        )"""
    )
    # migrate: add description column if missing
    voice_cols = [r[1] for r in conn.execute("PRAGMA table_info(voices)").fetchall()]
    if "description" not in voice_cols:
        conn.execute("ALTER TABLE voices ADD COLUMN description TEXT")
    conn.execute(
        """CREATE TABLE IF NOT EXISTS projects (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            created_at TEXT NOT NULL
        )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS project_entries (
            id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL,
            kind TEXT NOT NULL,
            content TEXT,
            file_path TEXT,
            description TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(project_id) REFERENCES projects(id) ON DELETE CASCADE
        )"""
    )
    # migrate: add description column if missing
    pe_cols = [r[1] for r in conn.execute("PRAGMA table_info(project_entries)").fetchall()]
    if "description" not in pe_cols:
        conn.execute("ALTER TABLE project_entries ADD COLUMN description TEXT")
    conn.execute(
        """CREATE TABLE IF NOT EXISTS mp_projects (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT,
            created_at TEXT NOT NULL
        )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS mp_map_elements (
            project_id TEXT PRIMARY KEY,
            nodes TEXT,
            links TEXT,
            FOREIGN KEY(project_id) REFERENCES mp_projects(id) ON DELETE CASCADE
        )"""
    )
    # migrate old single voice_path into voices table
    for r in conn.execute("SELECT id, voice_path, created_at FROM tasks WHERE voice_path IS NOT NULL").fetchall():
        exists = conn.execute("SELECT 1 FROM voices WHERE file_path=?", (r["voice_path"],)).fetchone()
        if not exists:
            conn.execute("INSERT INTO voices (id, task_id, file_path, created_at) VALUES (?,?,?,?)",
                         (uuid.uuid4().hex, r["id"], r["voice_path"], r["created_at"]))
    conn.commit()
    conn.close()


def voices_for(task_id, conn):
    rows = conn.execute("SELECT * FROM voices WHERE task_id=? ORDER BY created_at", (task_id,)).fetchall()
    return [{"id": r["id"], "url": "/" + r["file_path"], "description": r["description"]} for r in rows]

def row_to_task(row, conn=None):
    v = []
    if conn is not None:
        v = voices_for(row["id"], conn)
    # fallback: keep old voice_path as a voice entry if no voices rows
    if not v and row["voice_path"]:
        v = [{"id": None, "url": "/" + row["voice_path"]}]
    return {
        "id": row["id"],
        "text": row["text"],
        "done": bool(row["done"]),
        "priority": row["priority"],
        "time": row["time"],
        "date": row["task_date"],
        "voice_path": row["voice_path"],
        "voices": v,
        "description": row["description"],
    }


@app.route("/api/tasks", methods=["GET"])
def list_tasks():
    d = request.args.get("date")
    conn = get_db()
    if d:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE task_date=? ORDER BY created_at DESC", (d,)
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM tasks ORDER BY task_date DESC, created_at DESC").fetchall()
    out = [row_to_task(r, conn) for r in rows]
    conn.close()
    return jsonify(out)


@app.route("/api/tasks", methods=["POST"])
def create_task():
    data = request.get_json(force=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "text required"}), 400
    priority = data.get("priority", "medium")
    if priority not in ("high", "medium", "low"):
        priority = "medium"
    task_date = data.get("date") or date.today().isoformat()
    description = data.get("description")
    if isinstance(description, str):
        description = description.strip() or None
    now = datetime.now()
    task = {
        "id": uuid.uuid4().hex,
        "text": text,
        "done": False,
        "priority": priority,
        "time": now.strftime("%I:%M %p").lstrip("0"),
        "date": task_date,
        "voices": [],
        "description": description,
    }
    conn = get_db()
    conn.execute(
        "INSERT INTO tasks (id, text, done, priority, time, task_date, created_at, description) VALUES (?,?,?,?,?,?,?,?)",
        (task["id"], task["text"], 0, task["priority"], task["time"], task["date"], now.isoformat(), description),
    )
    conn.commit()
    conn.close()
    return jsonify(task), 201


@app.route("/api/tasks/<task_id>", methods=["PUT"])
def update_task(task_id):
    data = request.get_json(force=True) or {}
    conn = get_db()
    row = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "not found"}), 404
    text = data.get("text", row["text"])
    if isinstance(text, str):
        text = text.strip() or row["text"]
    done = data.get("done", bool(row["done"]))
    priority = data.get("priority", row["priority"])
    if priority not in ("high", "medium", "low"):
        priority = row["priority"]
    if "description" in data:
        description = data.get("description")
        if isinstance(description, str):
            description = description.strip() or None
    else:
        description = row["description"]
    conn.execute(
        "UPDATE tasks SET text=?, done=?, priority=?, description=? WHERE id=?",
        (text, 1 if done else 0, priority, description, task_id),
    )
    conn.commit()
    updated = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    out = row_to_task(updated, conn)
    conn.close()
    return jsonify(out)


@app.route("/api/tasks/<task_id>", methods=["DELETE"])
def delete_task(task_id):
    conn = get_db()
    for r in conn.execute("SELECT file_path FROM voices WHERE task_id=?", (task_id,)).fetchall():
        try:
            os.remove(os.path.join(ROOT, r["file_path"]))
        except OSError:
            pass
    row = conn.execute("SELECT voice_path FROM tasks WHERE id=?", (task_id,)).fetchone()
    if row and row["voice_path"]:
        try:
            os.remove(os.path.join(ROOT, row["voice_path"]))
        except OSError:
            pass
    conn.execute("DELETE FROM voices WHERE task_id=?", (task_id,))
    conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    conn.commit()
    conn.close()
    return "", 204


@app.route("/api/tasks/<task_id>/voices", methods=["GET"])
def list_voices(task_id):
    conn = get_db()
    rows = conn.execute("SELECT * FROM voices WHERE task_id=? ORDER BY created_at DESC", (task_id,)).fetchall()
    conn.close()
    return jsonify([{"id": r["id"], "url": "/" + r["file_path"], "created_at": r["created_at"]} for r in rows])


@app.route("/api/tasks/<task_id>/voices", methods=["POST"])
def add_voice(task_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "not found"}), 404
    f = request.files.get("audio")
    if f is not None and f.filename:
        raw = f.read()
        ext = os.path.splitext(f.filename)[1] or ".webm"
        content_type = f.content_type or "audio/webm"
        if not ext:
            ext = mimetypes.guess_extension(content_type) or ".webm"
    else:
        data = request.get_json(silent=True) or {}
        b64 = data.get("audio")
        if not b64:
            conn.close()
            return jsonify({"error": "no audio"}), 400
        import base64
        try:
            raw = base64.b64decode(b64.split(",")[-1])
        except Exception:
            conn.close()
            return jsonify({"error": "bad audio"}), 400
        ext = ".webm"
    vid = uuid.uuid4().hex
    fname = task_id + "_" + vid + ext
    rel = os.path.join("uploads", fname)
    with open(os.path.join(ROOT, rel), "wb") as fh:
        fh.write(raw)
    now = datetime.now()
    desc = data.get("description")
    if isinstance(desc, str):
        desc = desc.strip() or None
    conn.execute("INSERT INTO voices (id, task_id, file_path, description, created_at) VALUES (?,?,?,?,?)",
                 (vid, task_id, rel, desc, now.isoformat()))
    conn.commit()
    conn.close()
    return jsonify({"id": vid, "url": "/" + rel, "description": desc, "created_at": now.isoformat()}), 201


@app.route("/api/voices/<voice_id>", methods=["DELETE"])
def delete_voice(voice_id):
    conn = get_db()
    row = conn.execute("SELECT file_path FROM voices WHERE id=?", (voice_id,)).fetchone()
    if not row:
        conn.close()
        return "", 204
    try:
        os.remove(os.path.join(ROOT, row["file_path"]))
    except OSError:
        pass
    conn.execute("DELETE FROM voices WHERE id=?", (voice_id,))
    conn.commit()
    conn.close()
    return "", 204


@app.route("/api/voices/<voice_id>", methods=["PUT"])
def update_voice(voice_id):
    data = request.get_json(force=True) or {}
    description = data.get("description")
    if isinstance(description, str):
        description = description.strip() or None
    conn = get_db()
    conn.execute("UPDATE voices SET description=? WHERE id=?", (description, voice_id))
    conn.commit()
    conn.close()
    return jsonify({"id": voice_id, "description": description}), 200


@app.route("/uploads/<path:filename>")
def serve_upload(filename):
    return send_from_directory(UPLOADS, filename)


@app.route("/api/days", methods=["GET"])
def days_summary():
    n = int(request.args.get("n", 7))
    if n < 1 or n > 60:
        n = 7
    result = []
    today = date.today()
    for i in range(n - 1, -1, -1):
        d = today - timedelta(days=i)
        key = d.isoformat()
        conn = get_db()
        row = conn.execute(
            "SELECT COUNT(*) AS c, SUM(CASE WHEN done=1 THEN 1 ELSE 0 END) AS dn FROM tasks WHERE task_date=?",
            (key,),
        ).fetchone()
        conn.close()
        result.append({"date": key, "count": row["c"] or 0, "done": row["dn"] or 0})
    return jsonify(result)


# ---------- projects ----------
@app.route("/api/projects", methods=["GET"])
def list_projects():
    conn = get_db()
    rows = conn.execute("SELECT * FROM projects ORDER BY created_at DESC").fetchall()
    conn.close()
    return jsonify([{"id": r["id"], "title": r["title"], "created_at": r["created_at"]} for r in rows])


@app.route("/api/projects", methods=["POST"])
def create_project():
    data = request.get_json(force=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "title required"}), 400
    pid = uuid.uuid4().hex
    now = datetime.now()
    conn = get_db()
    conn.execute("INSERT INTO projects (id, title, created_at) VALUES (?,?,?)", (pid, title, now.isoformat()))
    conn.commit()
    conn.close()
    return jsonify({"id": pid, "title": title, "created_at": now.isoformat()}), 201


@app.route("/api/projects/<project_id>", methods=["DELETE"])
def delete_project(project_id):
    conn = get_db()
    for r in conn.execute("SELECT file_path FROM project_entries WHERE project_id=?", (project_id,)).fetchall():
        if r["file_path"]:
            try:
                os.remove(os.path.join(ROOT, r["file_path"]))
            except OSError:
                pass
    conn.execute("DELETE FROM project_entries WHERE project_id=?", (project_id,))
    conn.execute("DELETE FROM projects WHERE id=?", (project_id,))
    conn.commit()
    conn.close()
    return "", 204


@app.route("/api/projects/<project_id>/entries", methods=["GET"])
def list_project_entries(project_id):
    conn = get_db()
    rows = conn.execute("SELECT * FROM project_entries WHERE project_id=? ORDER BY created_at", (project_id,)).fetchall()
    conn.close()
    out = []
    for r in rows:
        e = {"id": r["id"], "kind": r["kind"], "created_at": r["created_at"], "description": r["description"]}
        if r["kind"] == "text":
            e["content"] = r["content"]
        else:
            e["url"] = "/" + r["file_path"] if r["file_path"] else None
            if r["content"]:
                e["content"] = r["content"]
        out.append(e)
    return jsonify(out)


@app.route("/api/projects/<project_id>/entries/text", methods=["POST"])
def add_project_text(project_id):
    data = request.get_json(force=True) or {}
    content = (data.get("content") or "").strip()
    if not content:
        return jsonify({"error": "content required"}), 400
    conn = get_db()
    if not conn.execute("SELECT 1 FROM projects WHERE id=?", (project_id,)).fetchone():
        conn.close()
        return jsonify({"error": "not found"}), 404
    eid = uuid.uuid4().hex
    now = datetime.now()
    conn.execute("INSERT INTO project_entries (id, project_id, kind, content, created_at) VALUES (?,?,?,?,?)",
                 (eid, project_id, "text", content, now.isoformat()))
    conn.commit()
    conn.close()
    return jsonify({"id": eid, "kind": "text", "content": content, "created_at": now.isoformat()}), 201


@app.route("/api/projects/<project_id>/entries/voice", methods=["POST"])
def add_project_voice(project_id):
    conn = get_db()
    if not conn.execute("SELECT 1 FROM projects WHERE id=?", (project_id,)).fetchone():
        conn.close()
        return jsonify({"error": "not found"}), 404
    f = request.files.get("audio")
    if f is not None and f.filename:
        raw = f.read()
        ext = os.path.splitext(f.filename)[1] or ".webm"
        if not ext:
            ext = ".webm"
    else:
        data = request.get_json(silent=True) or {}
        b64 = data.get("audio")
        if not b64:
            conn.close()
            return jsonify({"error": "no audio"}), 400
        import base64
        try:
            raw = base64.b64decode(b64.split(",")[-1])
        except Exception:
            conn.close()
            return jsonify({"error": "bad audio"}), 400
        ext = ".webm"
    eid = uuid.uuid4().hex
    fname = "proj_" + project_id + "_" + eid + ext
    rel = os.path.join("uploads", fname)
    with open(os.path.join(ROOT, rel), "wb") as fh:
        fh.write(raw)
    now = datetime.now()
    # Get description from form data or JSON
    description = None
    if f is not None and f.filename:
        # Form data - check for description field
        description = request.form.get("description")
    else:
        # JSON - already parsed as data
        description = data.get("description")
    if isinstance(description, str):
        description = description.strip() or None
    conn.execute("INSERT INTO project_entries (id, project_id, kind, content, file_path, description, created_at) VALUES (?,?,?,?,?,?,?)",
                 (eid, project_id, "voice", description, rel, description, now.isoformat()))
    conn.commit()
    conn.close()
    return jsonify({"id": eid, "kind": "voice", "url": "/" + rel, "content": description, "created_at": now.isoformat()}), 201


@app.route("/api/project-entries/<entry_id>", methods=["DELETE"])
def delete_project_entry(entry_id):
    conn = get_db()
    row = conn.execute("SELECT file_path FROM project_entries WHERE id=?", (entry_id,)).fetchone()
    if row and row["file_path"]:
        try:
            os.remove(os.path.join(ROOT, row["file_path"]))
        except OSError:
            pass
    conn.execute("DELETE FROM project_entries WHERE id=?", (entry_id,))
    conn.commit()
    conn.close()
    return "", 204


@app.route("/api/project-entries/<entry_id>", methods=["PUT"])
def update_project_entry(entry_id):
    data = request.get_json(force=True) or {}
    content = data.get("content")
    if isinstance(content, str):
        content = content.strip() or None
    conn = get_db()
    conn.execute("UPDATE project_entries SET content=? WHERE id=?", (content, entry_id))
    conn.commit()
    conn.close()
    return jsonify({"id": entry_id, "content": content}), 200


@app.route("/api/project-entries/<entry_id>/description", methods=["PUT"])
def update_project_entry_description(entry_id):
    data = request.get_json(force=True) or {}
    description = data.get("description")
    if isinstance(description, str):
        description = description.strip() or None
    conn = get_db()
    conn.execute("UPDATE project_entries SET description=? WHERE id=?", (description, entry_id))
    conn.commit()
    conn.close()
    return jsonify({"id": entry_id, "description": description}), 200


# ---------- map planner (ported from Koa) ----------
@app.route("/api/map/projects", methods=["GET"])
def mp_list_projects():
    conn = get_db()
    rows = conn.execute("SELECT * FROM mp_projects ORDER BY created_at DESC").fetchall()
    conn.close()
    return jsonify([{"id": r["id"], "title": r["title"], "description": r["description"], "created_at": r["created_at"]} for r in rows])


@app.route("/api/map/projects", methods=["POST"])
def mp_create_project():
    data = request.get_json(force=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "Project title is required"}), 400
    description = data.get("description") or ""
    pid = uuid.uuid4().hex
    now = datetime.now()
    conn = get_db()
    conn.execute("INSERT INTO mp_projects (id, title, description, created_at) VALUES (?,?,?,?)",
                 (pid, title, description, now.isoformat()))
    conn.execute("INSERT INTO mp_map_elements (project_id, nodes, links) VALUES (?,?,?)", (pid, "[]", "[]"))
    conn.commit()
    conn.close()
    return jsonify({"id": pid, "title": title, "description": description}), 201


@app.route("/api/map/projects/<project_id>", methods=["DELETE"])
def mp_delete_project(project_id):
    conn = get_db()
    cur = conn.execute("DELETE FROM mp_projects WHERE id=?", (project_id,))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        return jsonify({"error": "Project not found"}), 404
    return jsonify({"message": "Project deleted successfully", "id": project_id})


@app.route("/api/map/projects/<project_id>/map", methods=["GET"])
def mp_get_map(project_id):
    conn = get_db()
    project = conn.execute("SELECT * FROM mp_projects WHERE id=?", (project_id,)).fetchone()
    if not project:
        conn.close()
        return jsonify({"error": "Project not found"}), 404
    row = conn.execute("SELECT nodes, links FROM mp_map_elements WHERE project_id=?", (project_id,)).fetchone()
    if not row:
        conn.execute("INSERT INTO mp_map_elements (project_id, nodes, links) VALUES (?,?,?)", (project_id, "[]", "[]"))
        conn.commit()
        row = {"nodes": "[]", "links": "[]"}
    conn.close()
    return jsonify({
        "project": {"id": project["id"], "title": project["title"], "description": project["description"], "created_at": project["created_at"]},
        "nodes": json.loads(row["nodes"] or "[]"),
        "links": json.loads(row["links"] or "[]"),
    })


@app.route("/api/map/projects/<project_id>/map", methods=["POST"])
def mp_save_map(project_id):
    data = request.get_json(force=True) or {}
    nodes = data.get("nodes")
    links = data.get("links")
    if nodes is None or links is None:
        return jsonify({"error": "Both nodes and links fields are required"}), 400
    conn = get_db()
    if not conn.execute("SELECT 1 FROM mp_projects WHERE id=?", (project_id,)).fetchone():
        conn.close()
        return jsonify({"error": "Project not found"}), 404
    conn.execute(
        """INSERT INTO mp_map_elements (project_id, nodes, links)
           VALUES (?,?,?)
           ON CONFLICT(project_id) DO UPDATE SET nodes=excluded.nodes, links=excluded.links""",
        (project_id, json.dumps(nodes), json.dumps(links)),
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "Project map saved successfully"})


@app.route("/map-planner", defaults={"path": ""})
@app.route("/map-planner/", defaults={"path": ""})
@app.route("/map-planner/<path:path>")
def serve_map_planner(path):
    base = os.path.join(ROOT, "map-planner-dist")
    if path and os.path.isfile(os.path.join(base, path)):
        return send_from_directory(base, path)
    index = os.path.join(base, "index.html")
    if os.path.exists(index):
        return send_from_directory(base, "index.html")
    return ("Map Planner not built.", 503)


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve(path):
    if path.startswith("api/"):
        abort(404)
    full = os.path.join(STATIC, path)
    if path and os.path.isfile(full):
        return send_from_directory(STATIC, path)
    index = os.path.join(STATIC, "index.html")
    if os.path.exists(index):
        return send_from_directory(STATIC, "index.html")
    return (
        "Frontend not built. Run: cd frontend && npm install && npm run build",
        503,
    )


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
