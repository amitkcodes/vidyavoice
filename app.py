#!/usr/bin/env python3
"""
VidyaVoice RPi v4 — Offline AI Learning System for Rural India
+ New kid-friendly UI: voice answer 🎤, tap answer 👆, listen 🔊
+ Open-source SQLite Question Bank (10+ lakh questions, Class 1–6)
+ Random, non-repeating questions & shuffled options on every attempt
+ Timed tests, teacher question entry and CSV import — all offline.

Run:     python3 app.py            (first run builds data/question_bank.db automatically)
Access:  http://localhost:5000   or   http://10.42.0.1:5000 on the school hotspot
"""
import os
import random
import sqlite3
import subprocess
import sys
import threading
from datetime import date, datetime, timedelta

from flask import Flask, jsonify, render_template, request, session, Response

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
from database import qbank  # noqa: E402
from tools.import_csv import import_rows  # noqa: E402
from tools.export_csv import HEADER, rows as export_rows  # noqa: E402

app = Flask(__name__)
app.secret_key = os.environ.get("VV_SECRET", "vidyavoice-rpi-2024-v3")
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # CSV uploads up to 20 MB
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=60)  # kids stay logged in on their phone
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 7 * 24 * 3600         # fonts/css/js cached on phones
VERSION = "4.0.0"

DB_PATH = os.environ.get("VV_DB", os.path.join(BASE_DIR, "data", "vidyavoice.db"))
TEACHER_PIN = os.environ.get("VV_TEACHER_PIN", "1234")
CERT_DIR = os.path.join(BASE_DIR, "data", "certs")
HTTPS_PORT = int(os.environ.get("VV_HTTPS_PORT", "5443"))
HTTPS_ON = os.path.exists(os.path.join(CERT_DIR, "cert.pem")) and os.path.exists(os.path.join(CERT_DIR, "key.pem"))
QUIZ_SIZE = 10
_rng = random.SystemRandom()
_local = threading.local()


# ───────────────────────────────── connections
def ensure_question_bank():
    if not os.path.exists(qbank.QBANK_PATH):
        print("📚 Question bank not found — building it now (one time, a few minutes on RPi)...")
        subprocess.run([sys.executable, os.path.join(BASE_DIR, "build_question_bank.py"),
                        "--per-chapter", os.environ.get("VV_PER_CHAPTER", "20000")], check=False)
    c = qbank.connect()
    qbank.init_schema(c)
    c.close()


def qdb():
    if getattr(_local, "q", None) is None:
        _local.q = qbank.connect()
    return _local.q


def sdb():
    if getattr(_local, "s", None) is None:
        c = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
        c.row_factory = sqlite3.Row
        c.execute("PRAGMA journal_mode=WAL")
        _local.s = c
    return _local.s


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            class_grade INTEGER DEFAULT 3,
            avatar TEXT DEFAULT '🌱',
            created_at TEXT DEFAULT (datetime('now','localtime')),
            total_stars INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject TEXT,
            lesson_id TEXT,
            score INTEGER,
            total INTEGER,
            stars INTEGER,
            completed_at TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY(student_id) REFERENCES students(id)
        );
    """)
    cols = {r[1] for r in c.execute("PRAGMA table_info(progress)")}
    for col, typ in (("mode", "TEXT DEFAULT 'practice'"), ("time_taken", "INTEGER DEFAULT 0"),
                     ("class_grade", "INTEGER")):
        if col not in cols:
            c.execute(f"ALTER TABLE progress ADD COLUMN {col} {typ}")
    try:
        c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_student_name_class ON students(name, class_grade)")
    except sqlite3.IntegrityError:
        pass  # old DB has duplicates — keep working without the index
    c.execute("CREATE INDEX IF NOT EXISTS idx_progress_student ON progress(student_id, lesson_id)")
    c.commit()
    qbank.init_student_tables(c)
    c.close()


init_db()
ensure_question_bank()


def _warm_cache():
    """Read the question index once in the background so the first quizzes after boot are fast
    (SD-card reads are slow until the OS has the index in memory)."""
    try:
        c = qbank.connect()
        c.execute("SELECT chapter_id, COUNT(*), MIN(id), MAX(id) FROM questions GROUP BY chapter_id").fetchall()
        c.close()
    except Exception:  # noqa
        pass


threading.Thread(target=_warm_cache, daemon=True).start()


# ───────────────────────────────── helpers
def calculate_stars(score, total):
    pct = score / total if total > 0 else 0
    if pct >= 0.9:
        return 3
    if pct >= 0.6:
        return 2
    return 1


def current_grade():
    try:
        g = int(request.args.get("grade") or session.get("grade") or 3)
    except ValueError:
        g = 3
    return max(1, min(6, g))


def subjects_meta():
    return [dict(r) for r in qdb().execute("SELECT * FROM subjects ORDER BY sort")]


def teacher_ok():
    pin = request.headers.get("X-Teacher-Pin") or request.args.get("pin") or ""
    return pin == TEACHER_PIN


def need_teacher():
    return jsonify({"error": "Teacher PIN गलत है"}), 403


# ───────────────────────────────── student routes
@app.route("/")
def index():
    return render_template("index.html", version=VERSION)


@app.route("/api/config")
def config():
    return jsonify({"version": VERSION, "quiz_size": QUIZ_SIZE,
                    "https_port": HTTPS_PORT if HTTPS_ON else None})


def _student(sid):
    return sdb().execute("SELECT * FROM students WHERE id=?", (sid,)).fetchone() if sid else None


def _streak(days):
    """Consecutive days (ending today or yesterday) with at least one quiz."""
    have = set(days)
    d = date.today()
    if d.isoformat() not in have:
        d -= timedelta(days=1)
    n = 0
    while d.isoformat() in have:
        n += 1
        d -= timedelta(days=1)
    return n


@app.route("/api/me")
def me():
    st = _student(session.get("student_id"))
    if not st:
        return jsonify({"logged_in": False})
    s, sid = sdb(), st["id"]
    days = [r[0] for r in s.execute("SELECT DISTINCT substr(completed_at,1,10) FROM progress WHERE student_id=?",
                                    (sid,))]
    today = date.today().isoformat()
    acc = s.execute("SELECT COUNT(*), COALESCE(SUM(correct),0) FROM answers WHERE student_id=?", (sid,)).fetchone()
    recent = [dict(r) for r in s.execute("""SELECT subject, lesson_id, score, total, stars, mode, completed_at
        FROM progress WHERE student_id=? ORDER BY id DESC LIMIT 8""", (sid,))]
    return jsonify({
        "logged_in": True, "id": sid, "name": st["name"], "grade": st["class_grade"], "avatar": st["avatar"],
        "stars": st["total_stars"],
        "quizzes": s.execute("SELECT COUNT(*) FROM progress WHERE student_id=?", (sid,)).fetchone()[0],
        "today": s.execute("SELECT COUNT(*) FROM progress WHERE student_id=? AND substr(completed_at,1,10)=?",
                           (sid, today)).fetchone()[0],
        "answered": acc[0], "correct": acc[1], "accuracy": round(acc[1] * 100 / acc[0]) if acc[0] else 0,
        "streak": _streak(days), "recent": recent,
    })


@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"ok": True})


@app.route("/api/health")
def health():
    """Quick check page: open http://10.42.0.1:5000/api/health on a phone."""
    return jsonify({"ok": True, "app": "VidyaVoice v" + VERSION,
                    "questions": qdb().execute("SELECT COALESCE(SUM(q_count),0) FROM chapters").fetchone()[0]})


@app.route("/api/register", methods=["POST"])
def register():
    data = request.json or {}
    name = str(data.get("name", "")).strip()[:40]
    try:
        grade = max(1, min(6, int(data.get("grade", 3))))
    except ValueError:
        grade = 3
    avatar = data.get("avatar", "🌱")
    if not name:
        return jsonify({"error": "नाम लिखो"}), 400
    s = sdb()
    row = s.execute("SELECT id,total_stars FROM students WHERE name=? AND class_grade=?", (name, grade)).fetchone()
    if row:
        sid, stars = row["id"], row["total_stars"]
        s.execute("UPDATE students SET avatar=? WHERE id=?", (avatar, sid))
    else:
        cur = s.execute("INSERT INTO students (name,class_grade,avatar) VALUES (?,?,?)", (name, grade, avatar))
        sid, stars = cur.lastrowid, 0
    s.commit()
    session.permanent = True
    session.update(student_id=sid, student_name=name, grade=grade)
    return jsonify({"id": sid, "name": name, "stars": stars, "grade": grade})


@app.route("/api/subjects")
def subjects():
    sid, grade = session.get("student_id"), current_grade()
    out = []
    for sub in subjects_meta():
        ch = qdb().execute("SELECT id, q_count FROM chapters WHERE class_grade=? AND subject_key=? AND q_count>0",
                           (grade, sub["key"])).fetchall()
        if not ch:
            continue
        done = 0
        if sid:
            done = sdb().execute("""SELECT COUNT(DISTINCT lesson_id) FROM progress WHERE student_id=? AND subject=?
                                    AND mode='practice'""", (sid, sub["key"])).fetchone()[0]
        out.append({"key": sub["key"], "name": sub["name"], "icon": sub["icon"], "color": sub["color"],
                    "lessons": len(ch), "completed": min(done, len(ch)),
                    "questions": sum(r["q_count"] for r in ch)})
    return jsonify(out)


@app.route("/api/lessons/<subject>")
def lessons(subject):
    sid, grade = session.get("student_id"), current_grade()
    sub = qdb().execute("SELECT * FROM subjects WHERE key=?", (subject,)).fetchone()
    if not sub:
        return jsonify({"error": "Not found"}), 404
    rows = qdb().execute("""SELECT * FROM chapters WHERE class_grade=? AND subject_key=? AND q_count>0
                            ORDER BY level, id""", (grade, subject)).fetchall()
    result = []
    for ch in rows:
        prog = None
        if sid:
            prog = sdb().execute("""SELECT score,total,stars FROM progress WHERE student_id=? AND lesson_id=?
                                    ORDER BY id DESC LIMIT 1""", (sid, str(ch["id"]))).fetchone()
        result.append({"id": ch["id"], "title": ch["title"], "level": ch["level"], "content": ch["content"],
                       "example_visual": ch["visual"], "quiz_count": min(QUIZ_SIZE, ch["q_count"]),
                       "pool_size": ch["q_count"], "best_score": dict(prog) if prog else None})
    return jsonify({"subject": sub["name"], "icon": sub["icon"], "color": sub["color"], "lessons": result})


@app.route("/api/quiz/<int:chapter_id>")
def quiz(chapter_id):
    ch = qdb().execute("SELECT * FROM chapters WHERE id=?", (chapter_id,)).fetchone()
    if not ch:
        return jsonify({"error": "Lesson not found"}), 404
    n = max(1, min(50, request.args.get("n", QUIZ_SIZE, type=int)))
    sid = session.get("student_id")
    qs = qbank.pick_questions(qdb(), sdb(), sid, [chapter_id], n, _rng)
    qbank.mark_seen(sdb(), sid, qs)
    return jsonify({"lesson_id": chapter_id, "subject_key": ch["subject_key"], "title": ch["title"],
                    "mode": "practice", "questions": qs})


@app.route("/api/test/<subject>")
def timed_test(subject):
    """Timed test: n random questions mixed from all chapters of a subject (or 'all' subjects)."""
    grade = current_grade()
    n = max(5, min(100, request.args.get("n", 20, type=int)))
    minutes = max(1, min(120, request.args.get("minutes", 10, type=int)))
    if subject == "all":
        ids = [r[0] for r in qdb().execute("SELECT id FROM chapters WHERE class_grade=? AND q_count>0", (grade,))]
        title = f"🏆 मेगा टेस्ट — कक्षा {grade}"
    else:
        sub = qdb().execute("SELECT * FROM subjects WHERE key=?", (subject,)).fetchone()
        if not sub:
            return jsonify({"error": "Not found"}), 404
        ids = [r[0] for r in qdb().execute(
            "SELECT id FROM chapters WHERE class_grade=? AND subject_key=? AND q_count>0", (grade, subject))]
        title = f"⏱️ {sub['name']} टेस्ट — कक्षा {grade}"
    if not ids:
        return jsonify({"error": "इस कक्षा के लिए प्रश्न नहीं हैं"}), 404
    sid = session.get("student_id")
    qs = qbank.pick_questions(qdb(), sdb(), sid, ids, n, _rng)
    qbank.mark_seen(sdb(), sid, qs)
    return jsonify({"lesson_id": f"test_{subject}", "subject_key": subject, "title": title, "mode": "test",
                    "minutes": minutes, "questions": qs})


@app.route("/api/submit", methods=["POST"])
def submit():
    data = request.json or {}
    sid = session.get("student_id")
    if not sid:
        return jsonify({"error": "Login first"}), 401
    total = max(1, int(data.get("total", 1)))
    score = max(0, min(total, int(data.get("score", 0))))
    subject = str(data.get("subject", ""))
    lesson_id = str(data.get("lesson_id", ""))
    mode = "test" if data.get("mode") == "test" else "practice"
    stars = calculate_stars(score, total)
    s = sdb()
    s.execute("""INSERT INTO progress (student_id,subject,lesson_id,score,total,stars,mode,time_taken,class_grade)
                 VALUES (?,?,?,?,?,?,?,?,?)""",
              (sid, subject, lesson_id, score, total, stars, mode, int(data.get("time_taken") or 0),
               session.get("grade")))
    s.execute("UPDATE students SET total_stars=total_stars+? WHERE id=?", (stars, sid))
    s.commit()
    qbank.record_answers(s, sid, data.get("answers"))
    msgs = {3: ["शाबाश! एकदम सही! 🎉", "Excellent! Superb score! ⭐"],
            2: ["बहुत अच्छे! थोड़ी और practice करो 👍", "Good job! Keep practising! ⭐⭐"],
            1: ["कोशिश अच्छी थी! फिर try करो 😊", "Nice try! Practice makes perfect! ⭐"]}
    return jsonify({"stars": stars, "score": score, "total": total, "message": random.choice(msgs[stars]),
                    "percentage": round(score / total * 100)})


@app.route("/api/leaderboard")
def leaderboard():
    grade = request.args.get("grade", type=int)
    where, args = ("WHERE s.class_grade=?", [grade]) if grade else ("", [])
    rows = sdb().execute(f"""
        SELECT s.id, s.name, s.avatar, s.class_grade, s.total_stars, COUNT(DISTINCT p.lesson_id) AS lessons_done
        FROM students s LEFT JOIN progress p ON p.student_id=s.id {where}
        GROUP BY s.id ORDER BY s.total_stars DESC, s.id LIMIT 20""", args).fetchall()
    sid = session.get("student_id")
    return jsonify([{**dict(r), "me": r["id"] == sid} for r in rows])


@app.route("/api/dashboard")
def dashboard():
    s = sdb()
    stats = {
        "total_students": s.execute("SELECT COUNT(*) FROM students").fetchone()[0],
        "total_attempts": s.execute("SELECT COUNT(*) FROM progress").fetchone()[0],
        "avg_stars": round(s.execute("SELECT AVG(stars) FROM progress").fetchone()[0] or 0, 1),
        "total_questions": qdb().execute("SELECT COALESCE(SUM(q_count),0) FROM chapters").fetchone()[0],
        "subject_breakdown": [], "recent_activity": [],
    }
    for sub in subjects_meta():
        row = s.execute("SELECT COUNT(*) c, AVG(score*100.0/total) a FROM progress WHERE subject=?",
                        (sub["key"],)).fetchone()
        stats["subject_breakdown"].append({"subject": sub["name"], "icon": sub["icon"], "attempts": row["c"],
                                           "avg_score": round(row["a"] or 0, 1)})
    stats["recent_activity"] = [dict(r) for r in s.execute("""
        SELECT s.name, s.avatar, s.class_grade, p.subject, p.score, p.total, p.stars, p.mode, p.completed_at
        FROM progress p JOIN students s ON s.id=p.student_id ORDER BY p.id DESC LIMIT 20""")]
    return jsonify(stats)


@app.route("/api/ai-hint", methods=["POST"])
def hint():
    return jsonify({"hint": random.choice([
        "गलत नहीं, बस थोड़ा और सोचो! 🤔", "तुम कर सकते हो! एक और कोशिश करो 💪",
        "अच्छी कोशिश! Hint padhke soocho 🌟", "Himmat rakho! Tum bahut hoshiyaar ho ⭐",
        "Don't give up! Read the hint carefully 😊"])})


# ───────────────────────────────── teacher / admin routes (PIN protected)
@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    pin = str((request.json or {}).get("pin", ""))
    return jsonify({"ok": pin == TEACHER_PIN}), (200 if pin == TEACHER_PIN else 403)


@app.route("/api/admin/stats")
def admin_stats():
    if not teacher_ok():
        return need_teacher()
    q = qdb()
    table = []
    for g in range(1, 7):
        row = {"class": g}
        for sub in subjects_meta():
            row[sub["key"]] = q.execute("SELECT COALESCE(SUM(q_count),0) FROM chapters WHERE class_grade=? "
                                        "AND subject_key=?", (g, sub["key"])).fetchone()[0]
        row["total"] = sum(v for k, v in row.items() if k != "class")
        table.append(row)
    src = {r[0]: r[1] for r in q.execute("SELECT source, COUNT(*) FROM questions WHERE active=1 GROUP BY source")}
    size = os.path.getsize(qbank.QBANK_PATH) / 1e6 if os.path.exists(qbank.QBANK_PATH) else 0
    return jsonify({"subjects": subjects_meta(), "table": table, "by_source": src, "db_mb": round(size, 1),
                    "total": sum(r["total"] for r in table)})


@app.route("/api/admin/chapters")
def admin_chapters():
    if not teacher_ok():
        return need_teacher()
    grade = request.args.get("grade", type=int)
    subject = request.args.get("subject")
    sql, args = "SELECT id,class_grade,subject_key,chapter_key,title,q_count FROM chapters WHERE 1=1", []
    if grade:
        sql += " AND class_grade=?"
        args.append(grade)
    if subject:
        sql += " AND subject_key=?"
        args.append(subject)
    return jsonify([dict(r) for r in qdb().execute(sql + " ORDER BY class_grade, subject_key, level, id", args)])


@app.route("/api/admin/question", methods=["POST"])
def admin_add_question():
    if not teacher_ok():
        return need_teacher()
    d = request.json or {}
    try:
        grade = int(d.get("grade"))
        subject = qbank.subject_key(d.get("subject", ""))
        opts = [str(o).strip() for o in d.get("options", [])]
        ans = qbank.parse_answer(d.get("answer", ""), opts)
        q = qdb()
        if d.get("chapter_id"):
            cid = int(d["chapter_id"])
        else:
            cid = qbank.chapter_for_import(q, grade, subject, d.get("chapter") or "👩‍🏫 शिक्षक के प्रश्न")
        new_id = qbank.insert_question(q, cid, d.get("q", ""), opts, ans, d.get("hint", ""), d.get("spoken_q", ""),
                                       int(d.get("difficulty") or 1), "teacher")
        q.commit()
        qbank.refresh_counts(q, cid)
    except (ValueError, TypeError) as e:
        return jsonify({"error": str(e)}), 400
    if not new_id:
        return jsonify({"error": "यह प्रश्न पहले से मौजूद है (duplicate)"}), 409
    return jsonify({"ok": True, "id": new_id, "chapter_id": cid})


@app.route("/api/admin/import_csv", methods=["POST"])
def admin_import_csv():
    if not teacher_ok():
        return need_teacher()
    f = request.files.get("file")
    if not f:
        return jsonify({"error": "CSV file चुनो"}), 400
    raw = f.read()
    for enc in ("utf-8-sig", "utf-16", "cp1252"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        return jsonify({"error": "File UTF-8 CSV में save करो"}), 400
    return jsonify(import_rows(qdb(), text, "csv"))


@app.route("/api/admin/questions")
def admin_questions():
    if not teacher_ok():
        return need_teacher()
    sql = """SELECT q.id, q.q, q.options_json, q.answer, q.hint, q.difficulty, q.source, c.title chapter,
             c.class_grade, c.subject_key FROM questions q JOIN chapters c ON c.id=q.chapter_id WHERE q.active=1"""
    args = []
    for key, col in (("grade", "c.class_grade"), ("subject", "c.subject_key"), ("chapter_id", "c.id"),
                     ("source", "q.source")):
        v = request.args.get(key)
        if v:
            sql += f" AND {col}=?"
            args.append(v)
    search = request.args.get("search", "").strip()
    if search:
        sql += " AND q.q LIKE ?"
        args.append(f"%{search}%")
    limit = max(1, min(200, request.args.get("limit", 50, type=int)))
    offset = max(0, request.args.get("offset", 0, type=int))
    rows = qdb().execute(sql + " ORDER BY q.id DESC LIMIT ? OFFSET ?", args + [limit, offset]).fetchall()
    import json as _j
    return jsonify([{**dict(r), "options": _j.loads(r["options_json"])} for r in rows])


@app.route("/api/admin/question/<int:qid>", methods=["DELETE"])
def admin_delete_question(qid):
    if not teacher_ok():
        return need_teacher()
    q = qdb()
    row = q.execute("SELECT chapter_id FROM questions WHERE id=?", (qid,)).fetchone()
    if not row:
        return jsonify({"error": "Not found"}), 404
    q.execute("UPDATE questions SET active=0 WHERE id=?", (qid,))
    q.commit()
    qbank.refresh_counts(q, row["chapter_id"])
    return jsonify({"ok": True})


@app.route("/api/admin/export_csv")
def admin_export_csv():
    if not teacher_ok():
        return need_teacher()
    import csv
    import io
    all_src = request.args.get("all") == "1"
    grade = request.args.get("grade", type=int)
    subject = request.args.get("subject") or None

    def gen():
        buf = io.StringIO()
        w = csv.writer(buf)
        buf.write("\ufeff")
        w.writerow(HEADER)
        for i, r in enumerate(export_rows(qdb(), all_src, grade, subject)):
            w.writerow(r)
            if i % 500 == 0:
                yield buf.getvalue()
                buf.seek(0)
                buf.truncate()
        yield buf.getvalue()
    return Response(gen(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=vidyavoice_questions.csv"})


@app.route("/api/admin/template_csv")
def admin_template():
    with open(os.path.join(BASE_DIR, "sample_questions_template.csv"), encoding="utf-8") as f:
        return Response("\ufeff" + f.read(), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment; filename=question_template.csv"})


def _local_ips():
    ips = set()
    try:
        out = subprocess.run(["hostname", "-I"], capture_output=True, text=True, timeout=3).stdout
        ips.update(out.split())
    except Exception:
        pass
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))
        ips.add(s.getsockname()[0])
        s.close()
    except Exception:
        pass
    return sorted(i for i in ips if ":" not in i)


def _port_busy(port):
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("0.0.0.0", port))
            return False
        except OSError:
            return True


def _start_https():
    """Optional HTTPS server (port 5443) so phone browsers allow the microphone.
    Certificate is created by setup_rpi.sh or: bash tools/make_cert.sh"""
    if not HTTPS_ON:
        return False
    import ssl
    from werkzeug.serving import make_server
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(os.path.join(CERT_DIR, "cert.pem"), os.path.join(CERT_DIR, "key.pem"))
    try:
        srv = make_server("0.0.0.0", HTTPS_PORT, app, threaded=True, ssl_context=ctx)
    except OSError as e:
        print(f"   ⚠️  HTTPS port {HTTPS_PORT} not available: {e}")
        return False
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return True


if __name__ == "__main__":
    PORT = int(os.environ.get("VV_PORT", "5000"))
    print(f"\n🎙️ VidyaVoice RPi v{VERSION} Server Starting...")
    if _port_busy(PORT):
        print(f"\n⚠️  Port {PORT} is already in use.")
        print("   Most likely the VidyaVoice auto-start service is ALREADY running — that is fine!")
        print("   Just open  http://10.42.0.1:%d  on the phone. You do NOT need to run app.py again." % PORT)
        print("   To run it yourself from VS Code instead, first stop the service:")
        print("       sudo systemctl stop vidyavoice")
        sys.exit(1)
    https = _start_https()
    print(f"📡 Listening on ALL network interfaces, port {PORT}")
    print(f"   This computer:  http://localhost:{PORT}")
    for ip in _local_ips():
        print(f"   Phones/tablets: http://{ip}:{PORT}")
        if https:
            print(f"   🎤 With voice:  https://{ip}:{HTTPS_PORT}   (accept the warning once)")
    if "10.42.0.1" not in _local_ips():
        print("   ⚠️  10.42.0.1 not found — the Pi hotspot is not active on this machine.")
        print("      (Are you running this on your laptop instead of the Raspberry Pi?)")
    try:
        from waitress import serve
        # Each phone browser keeps up to 6 connections open, so the waitress default (100) would
        # stall new students after ~17 phones. poll() avoids the 1024-socket limit of select().
        serve(app, host="0.0.0.0", port=PORT, threads=int(os.environ.get("VV_THREADS", "12")),
              connection_limit=int(os.environ.get("VV_MAX_CONN", "3000")), backlog=2048,
              channel_timeout=60, asyncore_use_poll=True, ident="VidyaVoice")
    except ImportError:
        app.run(host="0.0.0.0", port=PORT, debug=False, threaded=True)
