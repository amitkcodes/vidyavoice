"""
VidyaVoice question-bank access layer (SQLite).

* data/question_bank.db  -> subjects, chapters, questions   (shared content)
* data/vidyavoice.db     -> students, progress, seen, answers (per-school data)

Random selection strategy
-------------------------
- Every quiz picks questions the student has NOT seen before in that chapter.
- Small chapters: load active ids, remove seen ids, random.sample().
- Huge chapters (lakhs of rows): random id probing between MIN(id) and MAX(id)
  using the (chapter_id, id) index -> O(log n) per pick, no full table scan.
- When a student has seen every question of a chapter, that chapter's history
  is cleared and the cycle starts again (in a new random order).
- Options of every question are shuffled again at runtime, so even a
  repeated question never shows the same A/B/C/D order.
- Light adaptivity: students with high recent accuracy get more hard
  questions; weaker students get more easy ones.
"""
import hashlib
import json
import os
import random
import sqlite3

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QBANK_PATH = os.environ.get("VV_QBANK", os.path.join(BASE_DIR, "data", "question_bank.db"))
SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")
SMALL_POOL = 3000
_sys_rng = random.SystemRandom()


def connect(path=None):
    path = path or QBANK_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)
    conn = sqlite3.connect(path, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_schema(conn):
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.commit()


def qhash(text):
    return hashlib.sha1(" ".join(str(text).split()).lower().encode("utf-8")).hexdigest()[:20]


# ---------------------------------------------------------------- subjects / chapters
def upsert_subjects(conn, subjects):
    for s in subjects:
        conn.execute("""INSERT INTO subjects(key,name,name_en,icon,color,sort) VALUES(?,?,?,?,?,?)
                        ON CONFLICT(key) DO UPDATE SET name=excluded.name, name_en=excluded.name_en,
                        icon=excluded.icon, color=excluded.color, sort=excluded.sort""",
                     (s["key"], s["name"], s.get("name_en", ""), s.get("icon", ""), s.get("color", "#888"),
                      s.get("sort", 0)))
    conn.commit()


def get_or_create_chapter(conn, grade, subject, key, title, level=1, content="", visual=""):
    row = conn.execute("SELECT id FROM chapters WHERE class_grade=? AND subject_key=? AND chapter_key=?",
                       (grade, subject, key)).fetchone()
    if row:
        conn.execute("UPDATE chapters SET title=?, level=?, content=?, visual=? WHERE id=?",
                     (title, level, content, visual, row["id"]))
        return row["id"]
    cur = conn.execute("""INSERT INTO chapters(class_grade,subject_key,chapter_key,title,level,content,visual)
                          VALUES(?,?,?,?,?,?,?)""", (grade, subject, key, title, level, content, visual))
    return cur.lastrowid


def refresh_counts(conn, chapter_id=None):
    if chapter_id:
        conn.execute("UPDATE chapters SET q_count=(SELECT COUNT(*) FROM questions WHERE chapter_id=? AND active=1) "
                     "WHERE id=?", (chapter_id, chapter_id))
    else:
        conn.execute("""UPDATE chapters SET q_count=(SELECT COUNT(*) FROM questions q
                        WHERE q.chapter_id=chapters.id AND q.active=1)""")
    conn.commit()


# ---------------------------------------------------------------- inserting
def validate(q, options, answer):
    if not str(q).strip():
        return "Question text is empty"
    opts = [str(o).strip() for o in options]
    if len(opts) != 4 or any(not o for o in opts):
        return "Exactly 4 non-empty options are needed"
    if len(set(opts)) != 4:
        return "Options must be different from each other"
    if not isinstance(answer, int) or not 0 <= answer <= 3:
        return "Answer must be A, B, C or D"
    return None


def insert_question(conn, chapter_id, q, options, answer, hint="", spoken_q="", difficulty=1,
                    source="auto", uniq=None):
    """Returns new id, or None if duplicate/invalid."""
    err = validate(q, options, answer)
    if err:
        raise ValueError(err)
    cur = conn.execute("""INSERT OR IGNORE INTO questions
        (chapter_id,q,options_json,answer,hint,spoken_q,difficulty,qhash,source)
        VALUES(?,?,?,?,?,?,?,?,?)""",
                       (chapter_id, str(q).strip(), json.dumps([str(o).strip() for o in options], ensure_ascii=False),
                        answer, hint or "", spoken_q or q, max(1, min(3, int(difficulty or 1))),
                        qhash(uniq if uniq is not None else q), source))
    return cur.lastrowid if cur.rowcount else None


def insert_many(conn, chapter_id, qdicts, source="auto"):
    rows = [(chapter_id, d["q"], json.dumps(d["options"], ensure_ascii=False), d["answer"], d.get("hint", ""),
             d.get("spoken_q") or d["q"], d.get("difficulty", 1), qhash(d.get("uniq", d["q"])), source)
            for d in qdicts]
    before = conn.total_changes
    conn.executemany("""INSERT OR IGNORE INTO questions
        (chapter_id,q,options_json,answer,hint,spoken_q,difficulty,qhash,source)
        VALUES(?,?,?,?,?,?,?,?,?)""", rows)
    return conn.total_changes - before


# ---------------------------------------------------------------- student side tables
STUDENT_TABLES = """
CREATE TABLE IF NOT EXISTS seen (
    student_id  INTEGER NOT NULL,
    question_id INTEGER NOT NULL,
    chapter_id  INTEGER NOT NULL,
    seen_at     TEXT DEFAULT (datetime('now','localtime')),
    PRIMARY KEY(student_id, chapter_id, question_id)
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS answers (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL,
    question_id INTEGER NOT NULL,
    correct     INTEGER NOT NULL,
    answered_at TEXT DEFAULT (datetime('now','localtime'))
);
CREATE INDEX IF NOT EXISTS idx_answers_student ON answers(student_id, id);
"""


def init_student_tables(sconn):
    sconn.executescript(STUDENT_TABLES)
    sconn.commit()


def recent_accuracy(sconn, student_id, n=40):
    rows = sconn.execute("SELECT correct FROM answers WHERE student_id=? ORDER BY id DESC LIMIT ?",
                         (student_id, n)).fetchall()
    if len(rows) < 8:
        return None
    return sum(r[0] for r in rows) / len(rows)


def _diff_weights(acc):
    if acc is None:
        return {1: 1.0, 2: 1.0, 3: 0.8}
    if acc >= 0.85:
        return {1: 0.5, 2: 1.0, 3: 1.6}
    if acc < 0.5:
        return {1: 1.6, 2: 1.0, 3: 0.4}
    return {1: 1.0, 2: 1.2, 3: 1.0}


def _seen_ids(sconn, student_id, chapter_id):
    if not student_id:
        return set()
    return {r[0] for r in sconn.execute("SELECT question_id FROM seen WHERE student_id=? AND chapter_id=?",
                                        (student_id, chapter_id))}


def _pick_from_chapter(conn, sconn, student_id, chapter_id, k, weights, exclude, rng):
    if k <= 0:
        return []
    stat = conn.execute("SELECT COUNT(*) c, MIN(id) lo, MAX(id) hi FROM questions WHERE chapter_id=? AND active=1",
                        (chapter_id,)).fetchone()
    if not stat["c"]:
        return []
    seen = _seen_ids(sconn, student_id, chapter_id)
    if student_id and len(seen) >= stat["c"]:
        # every question seen -> start a fresh cycle for this chapter
        sconn.execute("DELETE FROM seen WHERE student_id=? AND chapter_id=?", (student_id, chapter_id))
        sconn.commit()
        seen = set()
    blocked = seen | exclude

    if stat["c"] <= SMALL_POOL:
        rows = conn.execute("SELECT id, difficulty FROM questions WHERE chapter_id=? AND active=1",
                            (chapter_id,)).fetchall()
        def wshuffle(rs):  # weighted random order (Efraimidis–Spirakis)
            return sorted(rs, key=lambda r: rng.random() ** (1.0 / weights.get(r["difficulty"], 1.0)), reverse=True)
        unseen = wshuffle([r for r in rows if r["id"] not in blocked])
        if len(unseen) < k:  # not enough unseen -> ALL unseen first, then top up with seen ones (no duplicates)
            unseen += wshuffle([r for r in rows if r["id"] in seen and r["id"] not in exclude])
        return [r["id"] for r in unseen[:k]]

    picked, tries = [], 0
    while len(picked) < k and tries < k * 60:
        tries += 1
        rid = rng.randint(stat["lo"], stat["hi"])
        r = conn.execute("SELECT id, difficulty FROM questions WHERE chapter_id=? AND active=1 AND id>=? "
                         "ORDER BY id LIMIT 1", (chapter_id, rid)).fetchone()
        if not r or r["id"] in blocked or r["id"] in picked:
            continue
        if rng.random() > weights.get(r["difficulty"], 1.0) / 1.6:
            continue
        picked.append(r["id"])
    return picked


def _load(conn, ids, rng):
    if not ids:
        return []
    marks = ",".join("?" * len(ids))
    rows = {r["id"]: r for r in conn.execute(
        f"SELECT q.*, c.subject_key, c.title AS chapter_title FROM questions q JOIN chapters c ON c.id=q.chapter_id "
        f"WHERE q.id IN ({marks})", ids)}
    out = []
    for i in ids:
        r = rows.get(i)
        if not r:
            continue
        opts = json.loads(r["options_json"])
        order = list(range(len(opts)))
        rng.shuffle(order)                      # fresh option order every time
        out.append({
            "id": r["id"], "chapter_id": r["chapter_id"], "subject": r["subject_key"],
            "chapter": r["chapter_title"], "q": r["q"], "spoken_q": r["spoken_q"] or r["q"],
            "options": [opts[j] for j in order], "answer": order.index(r["answer"]),
            "hint": r["hint"] or "ध्यान से सोचो 🤔", "difficulty": r["difficulty"],
        })
    return out


def pick_questions(conn, sconn, student_id, chapter_ids, n, rng=None):
    """Pick n random, not-yet-seen questions spread over chapter_ids."""
    rng = rng or _sys_rng
    chapter_ids = list(chapter_ids)
    if not chapter_ids:
        return []
    weights = _diff_weights(recent_accuracy(sconn, student_id) if student_id else None)
    # spread n over chapters randomly
    alloc = {c: 0 for c in chapter_ids}
    order = chapter_ids[:]
    rng.shuffle(order)
    for i in range(n):
        alloc[order[i % len(order)]] += 1
    ids, exclude = [], set()
    for c, k in alloc.items():
        got = _pick_from_chapter(conn, sconn, student_id, c, k, weights, exclude, rng)
        ids += got
        exclude.update(got)
    if len(ids) < n:  # some chapters were small; top up from any chapter
        for c in rng.sample(chapter_ids, len(chapter_ids)):
            got = _pick_from_chapter(conn, sconn, student_id, c, n - len(ids), weights, set(ids), rng)
            ids += got
            if len(ids) >= n:
                break
    rng.shuffle(ids)                             # random question order
    return _load(conn, ids[:n], rng)


def mark_seen(sconn, student_id, questions):
    if not student_id:
        return
    sconn.executemany("INSERT OR IGNORE INTO seen(student_id,question_id,chapter_id) VALUES(?,?,?)",
                      [(student_id, q["id"], q["chapter_id"]) for q in questions])
    sconn.commit()


def record_answers(sconn, student_id, answers):
    rows = []
    for a in answers or []:
        try:
            rows.append((student_id, int(a["id"]), 1 if a.get("correct") else 0))
        except (KeyError, TypeError, ValueError):
            continue
    if rows:
        sconn.executemany("INSERT INTO answers(student_id,question_id,correct) VALUES(?,?,?)", rows)
        sconn.commit()
    return len(rows)


# ---------------------------------------------------------------- lookups
SUBJECT_ALIASES = {
    "maths": "ganit", "math": "ganit", "ganit": "ganit", "गणित": "ganit",
    "science": "vigyan", "evs": "vigyan", "vigyan": "vigyan", "विज्ञान": "vigyan",
    "hindi": "hindi", "हिंदी": "hindi", "english": "english", "eng": "english",
    "reasoning": "tark", "tark": "tark", "तर्कशक्ति": "tark",
    "activity": "gatividhi", "gk": "gatividhi", "gatividhi": "gatividhi", "गतिविधि": "gatividhi",
    "time": "gatividhi",
}


def subject_key(s):
    return SUBJECT_ALIASES.get(str(s).strip().lower(), str(s).strip().lower())


def parse_answer(ans, options):
    a = str(ans).strip()
    if a.upper() in ("A", "B", "C", "D"):
        return "ABCD".index(a.upper())
    if a in ("1", "2", "3", "4"):
        return int(a) - 1
    for i, o in enumerate(options):
        if str(o).strip() == a:
            return i
    raise ValueError(f"Answer '{ans}' is not A-D / 1-4 / option text")


def chapter_for_import(conn, grade, subject, chapter):
    """Find chapter by key or title in a class+subject; create a teacher chapter if missing."""
    chapter = str(chapter).strip() or "teacher"
    row = conn.execute("""SELECT id FROM chapters WHERE class_grade=? AND subject_key=?
                          AND (chapter_key=? OR title=?)""", (grade, subject, chapter, chapter)).fetchone()
    if row:
        return row["id"]
    if not conn.execute("SELECT 1 FROM subjects WHERE key=?", (subject,)).fetchone():
        raise ValueError(f"Unknown subject '{subject}'")
    key = "t_" + qhash(chapter)[:10]
    return get_or_create_chapter(conn, grade, subject, key, chapter, 1, "👩‍🏫 शिक्षक द्वारा जोड़े गए प्रश्न", "📝")
