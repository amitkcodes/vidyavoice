#!/usr/bin/env python3
"""
VidyaVoice v4 — complete automatic test suite.

  python3 tests/run_tests.py            # all phases (UI phase needs Playwright, voice phase needs node or Playwright)
  python3 tests/run_tests.py --quick    # skip the slow full-database scan

Phases
  1. Question generators      every chapter makes valid 4-option questions
  2. Database integrity       every stored question is valid, counts are correct
  3. Randomness               answer position is uniform A/B/C/D, option order changes, no repeats
  4. API                      every student + teacher endpoint (uses a temporary copy — real data untouched)
  5. Voice engine             spoken answer matching + speech text (Hindi / English / letters)
  6. UI end-to-end            real browser: login → quiz → result → test → teacher; checks 100% offline
  7. Speed                    quiz loading time on the big question bank

A Markdown report is written to docs/TEST_REPORT.md
"""
import io
import json
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
QUICK = "--quick" in sys.argv
REAL_QBANK = os.path.join(ROOT, "data", "question_bank.db")

RESULTS = []   # (phase, name, ok, detail)


def check(phase, name, ok, detail=""):
    RESULTS.append((phase, name, bool(ok), str(detail)))
    print(f"  {'✅' if ok else '❌'} {name}" + (f"  — {detail}" if detail else ""))
    return ok


def skip(phase, name, why):
    RESULTS.append((phase, name, None, why))
    print(f"  ⏭️  {name} — skipped: {why}")


# ═══════════════════════════════════════════════ 1. generators
def phase_generators():
    P = "1. Generators"
    print(f"\n{P}")
    from generators import ALL_CHAPTERS, SUBJECTS
    keys = [c["key"] for c in ALL_CHAPTERS]
    check(P, "Chapter keys are unique", len(keys) == len(set(keys)), f"{len(keys)} chapters")
    subj = {s["key"] for s in SUBJECTS}
    check(P, "6 subjects defined", len(subj) == 6, ", ".join(sorted(subj)))
    cover = {(c["class"], c["subject"]) for c in ALL_CHAPTERS}
    missing = [(g, s) for g in range(1, 7) for s in subj if (g, s) not in cover]
    check(P, "Every class 1–6 has every subject", not missing, f"missing: {missing}" if missing else "36/36")
    time_ch = [c for c in ALL_CHAPTERS if "time" in c["key"]]
    check(P, "⏰ Time-activity chapters for all classes", len({c['class'] for c in time_ch}) == 6, f"{len(time_ch)} chapters")
    bad, errs, total = [], [], 0
    for ch in ALL_CHAPTERS:
        rng = random.Random(ch["key"])
        for _ in range(300):
            try:
                q = ch["gen"](rng)
            except Exception as e:  # noqa
                errs.append(f"{ch['key']}: {e!r}")
                break
            if q is None:
                continue
            total += 1
            o = q["options"]
            if (len(o) != 4 or len(set(o)) != 4 or not 0 <= q["answer"] < 4 or not str(q["q"]).strip()
                    or any(not str(x).strip() for x in o)):
                bad.append(ch["key"])
                break
    check(P, "Generators never crash", not errs, "; ".join(errs[:3]) or f"{len(ALL_CHAPTERS)} chapters × 300 samples")
    check(P, "Every generated question has 4 different options + valid answer", not bad,
          ", ".join(bad[:5]) or f"{total:,} questions checked")


# ═══════════════════════════════════════════════ 2. database
def phase_database():
    P = "2. Database"
    print(f"\n{P}")
    import sqlite3
    if not os.path.exists(REAL_QBANK):
        return skip(P, "Question bank", "data/question_bank.db not built yet")
    c = sqlite3.connect(REAL_QBANK)
    total = c.execute("SELECT COUNT(*) FROM questions WHERE active=1").fetchone()[0]
    size = os.path.getsize(REAL_QBANK) / 1e6
    check(P, "Question bank size", total >= 100000, f"{total:,} active questions · {size:.0f} MB")
    idx = {r[1] for r in c.execute("SELECT * FROM sqlite_master WHERE type='index'")}
    check(P, "Fast-lookup indexes exist", {"idx_q_chapter", "idx_q_chapter_diff"} <= idx)
    mism = c.execute("""SELECT COUNT(*) FROM chapters ch WHERE q_count !=
        (SELECT COUNT(*) FROM questions q WHERE q.chapter_id=ch.id AND q.active=1)""").fetchone()[0]
    check(P, "Chapter question counts are correct", mism == 0, f"{mism} mismatched")
    per = c.execute("""SELECT class_grade, COUNT(DISTINCT subject_key), SUM(q_count) FROM chapters GROUP BY class_grade""").fetchall()
    check(P, "All classes have 6 subjects with questions", all(r[1] == 6 and r[2] > 0 for r in per),
          " · ".join(f"C{r[0]}: {r[2]:,}" for r in per))
    if QUICK:
        rows = c.execute("SELECT q, options_json, answer FROM questions ORDER BY RANDOM() LIMIT 50000")
        label = "50,000 random rows"
    else:
        rows = c.execute("SELECT q, options_json, answer FROM questions")
        label = f"all {total:,} rows"
    bad = n = 0
    ans_pos = Counter()
    for q, o, a in rows:
        n += 1
        try:
            o = json.loads(o)
            if len(o) != 4 or len(set(o)) != 4 or not 0 <= a < 4 or not q.strip() or any(not str(x).strip() for x in o):
                bad += 1
            ans_pos[a] += 1
        except Exception:  # noqa
            bad += 1
    check(P, "Every stored question is valid (4 distinct options, answer A–D)", bad == 0, f"{label} · {bad} bad")
    dup = c.execute("SELECT COUNT(*) FROM (SELECT chapter_id, qhash FROM questions GROUP BY 1,2 HAVING COUNT(*)>1)").fetchone()[0]
    check(P, "No duplicate questions inside a chapter", dup == 0)
    c.close()


# ═══════════════════════════════════════════════ 3. randomness
def chi2(counts, k=4):
    n = sum(counts.get(i, 0) for i in range(k))
    e = n / k
    return sum((counts.get(i, 0) - e) ** 2 / e for i in range(k))


def phase_randomness():
    P = "3. Randomness"
    print(f"\n{P}")
    import sqlite3
    from database import qbank
    if not os.path.exists(REAL_QBANK):
        return skip(P, "Randomness", "question bank missing")
    q = qbank.connect(REAL_QBANK)
    s = sqlite3.connect(":memory:")
    s.row_factory = sqlite3.Row
    qbank.init_student_tables(s)
    rng = random.SystemRandom()
    big = q.execute("SELECT id FROM chapters WHERE q_count>=5000 ORDER BY q_count DESC LIMIT 1").fetchone()[0]
    all_g4 = [r[0] for r in q.execute("SELECT id FROM chapters WHERE class_grade=4 AND q_count>0")]

    # a) correct answer position is uniform over A/B/C/D
    pos = Counter()
    for _ in range(400):
        for x in qbank.pick_questions(q, s, None, all_g4, 10, rng):
            pos[x["answer"]] += 1
    n = sum(pos.values())
    shares = " ".join(f"{'ABCD'[i]}={pos[i] * 100 / n:.1f}%" for i in range(4))
    check(P, "Correct answer is equally likely at A/B/C/D", chi2(pos) < 16.27, f"{n:,} questions · {shares} · χ²={chi2(pos):.2f}")

    # b) the SAME question gets a new option order each time
    qid = q.execute("SELECT id FROM questions WHERE chapter_id=? LIMIT 1", (big,)).fetchone()[0]
    orders = Counter(tuple(qbank._load(q, [qid], rng)[0]["options"]) for _ in range(300))
    check(P, "Same question → options shuffled every time", len(orders) >= 20, f"{len(orders)}/24 possible orders seen in 300 loads")
    corr = all(x["options"][x["answer"]] == json.loads(q.execute("SELECT options_json, answer FROM questions WHERE id=?", (qid,))
                                                          .fetchone()[0])[q.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()[0]]
               for x in (qbank._load(q, [qid], rng)[0] for _ in range(50)))
    check(P, "After shuffling, the marked answer is still the right one", corr)

    # c) one student never gets a repeat (20 quizzes × 10 in one chapter)
    seen = []
    for _ in range(20):
        qs = qbank.pick_questions(q, s, 1, [big], 10, rng)
        qbank.mark_seen(s, 1, qs)
        seen += [x["id"] for x in qs]
    check(P, "No repeated question for a student (200 in a row)", len(seen) == len(set(seen)) == 200, f"{len(set(seen))} unique")

    # d) two students get different questions
    a = {x["id"] for x in qbank.pick_questions(q, s, 2, [big], 10, rng)}
    b = {x["id"] for x in qbank.pick_questions(q, s, 3, [big], 10, rng)}
    check(P, "Two students get different question sets", len(a & b) <= 1, f"overlap {len(a & b)}/10")

    # e) question order inside a test is random
    firsts = Counter(qbank.pick_questions(q, s, None, all_g4, 20, rng)[0]["subject"] for _ in range(120))
    check(P, "Mixed test: subjects appear in random order", len(firsts) >= 5, dict(firsts))

    # f) small chapter: all questions seen once, then a fresh cycle starts
    small = q.execute("SELECT id, q_count FROM chapters WHERE q_count BETWEEN 25 AND 60 LIMIT 1").fetchone()
    if small:
        cid, cnt = small
        got = []
        for _ in range(math.ceil(cnt / 10)):
            qs = qbank.pick_questions(q, s, 9, [cid], 10, rng)
            qbank.mark_seen(s, 9, qs)
            got += [x["id"] for x in qs]
        all_ids = {r[0] for r in q.execute("SELECT id FROM questions WHERE chapter_id=? AND active=1", (cid,))}
        full = (cnt // 10) * 10
        more = qbank.pick_questions(q, s, 9, [cid], 10, rng)
        check(P, "Small chapter: every question once, then new cycle",
              len(set(got[:full])) == full and set(got) == all_ids and len(more) == 10,
              f"{cnt} questions · all seen in {math.ceil(cnt / 10)} quizzes, then restarted")
    q.close()


# ═══════════════════════════════════════════════ 4. API
def phase_api():
    P = "4. API"
    print(f"\n{P}")
    tmp = tempfile.mkdtemp(prefix="vvtest_")
    qb = os.path.join(tmp, "qb.db")
    subprocess.run([sys.executable, os.path.join(ROOT, "build_question_bank.py"), "--per-chapter", "300", "--db", qb],
                   check=True, stdout=subprocess.DEVNULL)
    os.environ["VV_QBANK"] = qb
    os.environ["VV_DB"] = os.path.join(tmp, "students.db")
    os.environ["VV_TEACHER_PIN"] = "4321"
    for m in [m for m in list(sys.modules) if m in ("app",) or m.startswith("database") or m.startswith("tools")]:
        del sys.modules[m]
    import app as A
    c = A.app.test_client()
    H = {"X-Teacher-Pin": "4321"}
    try:
        r = c.get("/")
        check(P, "Home page loads", r.status_code == 200 and b"VidyaVoice" in r.data)
        for f in ("css/app.css", "js/app.js", "js/voice.js", "fonts/baloo-2-devanagari-700-normal.woff2"):
            check(P, f"Static file /static/{f}", c.get("/static/" + f).status_code == 200)
        check(P, "/api/config", c.get("/api/config").json["version"].startswith("4"))
        check(P, "/api/me before login → logged_in false", c.get("/api/me").json["logged_in"] is False)
        check(P, "Register needs a name", c.post("/api/register", json={"name": "", "grade": 3}).status_code == 400)
        r = c.post("/api/register", json={"name": "टेस्ट बच्चा", "grade": 3, "avatar": "🦁"}).json
        check(P, "Register student", r.get("grade") == 3 and r.get("id"))
        me = c.get("/api/me").json
        check(P, "/api/me after login", me["logged_in"] and me["name"] == "टेस्ट बच्चा" and me["stars"] == 0)
        subs = c.get("/api/subjects").json
        check(P, "/api/subjects gives 6 subjects for class 3", len(subs) == 6, [s["key"] for s in subs])
        les = c.get("/api/lessons/ganit").json["lessons"]
        check(P, "/api/lessons/ganit", len(les) > 3)
        check(P, "Unknown subject → 404", c.get("/api/lessons/xyz").status_code == 404)
        qz = c.get(f"/api/quiz/{les[0]['id']}?n=10").json
        check(P, "/api/quiz returns 10 questions", len(qz["questions"]) == 10)
        ok = all(len(set(x["options"])) == 4 and 0 <= x["answer"] < 4 for x in qz["questions"])
        check(P, "Quiz questions have 4 options + answer", ok)
        qz2 = c.get(f"/api/quiz/{les[0]['id']}?n=10").json
        check(P, "Next quiz has new questions", not ({x['id'] for x in qz['questions']} & {x['id'] for x in qz2['questions']}))
        t = c.get("/api/test/all?n=20&minutes=10").json
        check(P, "/api/test/all (mega test)", len(t["questions"]) == 20 and t["minutes"] == 10 and len({x['subject'] for x in t['questions']}) >= 4)
        check(P, "/api/test/<subject>", len(c.get("/api/test/english?n=10&minutes=5").json["questions"]) == 10)
        ans = [{"id": x["id"], "correct": i < 9} for i, x in enumerate(qz["questions"])]
        r = c.post("/api/submit", json={"lesson_id": str(les[0]["id"]), "subject": "ganit", "score": 9, "total": 10,
                                        "answers": ans, "mode": "practice", "time_taken": 95}).json
        check(P, "/api/submit gives stars", r["stars"] == 3 and r["percentage"] == 90)
        me = c.get("/api/me").json
        check(P, "Stats updated (stars, accuracy, streak, today)", me["stars"] == 3 and me["accuracy"] == 90 and me["streak"] == 1 and me["today"] == 1)
        lb = c.get("/api/leaderboard?grade=3").json
        check(P, "/api/leaderboard marks me", lb and lb[0]["me"] is True)
        check(P, "/api/dashboard", c.get("/api/dashboard").json["total_students"] == 1)
        # teacher
        check(P, "Teacher API blocked without PIN", c.get("/api/admin/stats").status_code == 403)
        check(P, "Wrong PIN rejected", c.post("/api/admin/login", json={"pin": "1111"}).status_code == 403)
        check(P, "Correct PIN accepted", c.post("/api/admin/login", json={"pin": "4321"}).status_code == 200)
        st = c.get("/api/admin/stats", headers=H).json
        check(P, "/api/admin/stats table", len(st["table"]) == 6 and st["total"] > 0)
        body = {"grade": 3, "subject": "maths", "chapter": "मेरे सवाल", "q": "टेस्ट: 12 × 3 = ?", "options": ["36", "33", "39", "30"], "answer": "A", "hint": "12+12+12"}
        r = c.post("/api/admin/question", headers=H, json=body)
        check(P, "Teacher adds a question", r.status_code == 200 and r.json["ok"])
        new_id, chap = r.json["id"], r.json["chapter_id"]
        check(P, "Duplicate question refused", c.post("/api/admin/question", headers=H, json=body).status_code == 409)
        bad = dict(body, q="x", options=["1", "1", "2", "3"])
        check(P, "Invalid options refused", c.post("/api/admin/question", headers=H, json=bad).status_code == 400)
        got = c.get(f"/api/quiz/{chap}?n=5").json["questions"]
        check(P, "Teacher question appears in quiz", any(x["id"] == new_id for x in got))
        found = c.get("/api/admin/questions?source=teacher", headers=H).json
        check(P, "Search teacher questions", any(x["id"] == new_id for x in found))
        check(P, "Hide (delete) a question", c.delete(f"/api/admin/question/{new_id}", headers=H).json.get("ok"))
        with open(os.path.join(ROOT, "sample_questions_template.csv"), "rb") as f:
            r = c.post("/api/admin/import_csv", headers=H, data={"file": (io.BytesIO(f.read()), "t.csv")},
                       content_type="multipart/form-data").json
        check(P, "CSV import", r["added"] >= 5 and r["error_count"] == 0, f"added {r['added']}")
        e = c.get("/api/admin/export_csv?pin=4321")
        check(P, "CSV export", e.status_code == 200 and b"option_a" in e.data)
        check(P, "CSV template download", c.get("/api/admin/template_csv").status_code == 200)
        check(P, "Logout", c.post("/api/logout", json={}).json["ok"] and not c.get("/api/me").json["logged_in"])
        check(P, "Submit without login → 401", c.post("/api/submit", json={"score": 1, "total": 1}).status_code == 401)
    except Exception as ex:  # noqa
        check(P, "API phase crashed", False, repr(ex))
        traceback.print_exc()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        for k in ("VV_QBANK", "VV_DB", "VV_TEACHER_PIN"):
            os.environ.pop(k, None)


# ═══════════════════════════════════════════════ 5. voice engine
VOICE_CASES = [
    # spoken alternatives, options, expected index
    (["सात"], ["5", "7", "8", "6"], 1),
    (["twelve"], ["10", "11", "12", "13"], 2),
    (["बारह"], ["10", "11", "12", "13"], 2),
    (["बी"], ["सेब", "आम", "केला", "अंगूर"], 1),
    (["ऑप्शन सी"], ["सेब", "आम", "केला", "अंगूर"], 2),
    (["option D"], ["cat", "dog", "cow", "hen"], 3),
    (["तीसरा"], ["सेब", "आम", "केला", "अंगूर"], 2),
    (["पहला वाला"], ["सेब", "आम", "केला", "अंगूर"], 0),
    (["दिल"], ["दिल (हृदय)", "फेफड़े", "पेट (आमाशय)", "दाँत"], 0),
    (["मोर"], ["बाघ 🐅", "मोर 🦚", "कमल 🪷", "आम 🥭"], 1),
    (["सफेद"], ["लाल", "सफ़ेद", "काला", "नीला"], 1),
    (["दो घंटे पैंतालीस मिनट"], ["2 घंटे 55 मिनट", "2 घंटे 45 मिनट", "1 घंटे 45 मिनट", "2 घंटे 30 मिनट"], 1),
    (["ए"], ["ट", "ण", "प", "ए"], 3),          # vowel option wins over letter "A"
    (["kitten"], ["puppy", "kitten", "calf", "cub"], 1),
    (["bus"], ["Bus", "Mango", "Chair", "Pen"], 0),
    (["गाय"], ["शेर", "गाय", "बाघ", "भेड़िया"], 1),
    (["Mumbai"], ["मुंबई", "दिल्ली", "कोलकाता", "चेन्नई"], -1),   # different script: no false match
    (["कुछ भी नहीं पता"], ["सेब", "आम", "केला", "अंगूर"], -1),
    (["100"], ["100 / 112", "101", "108 / 102", "1098"], 0),
    (["sunday"], ["सोमवार", "रविवार", "बुधवार", "शनिवार"], 1),
]
SPEECH_CASES = [("7 × 5 = ?", ["गुणा", "बराबर"]), ("12 ÷ 4 = ?", ["भाग"]), ("गाय : दूध :: मुर्गी : ?", ["वैसे ही"]),
                ("पानी 100°C पर उबलता है", ["डिग्री सेल्सियस"]), ("मोर 🦚", ["मोर"])]


def js_voice_program():
    src = open(os.path.join(ROOT, "static", "js", "voice.js"), encoding="utf-8").read()
    return ("var window={isSecureContext:true};var location={hostname:'localhost'};" + src +
            f";var VV=window.VV;var cases={json.dumps(VOICE_CASES, ensure_ascii=False)};"
            f"var sp={json.dumps(SPEECH_CASES, ensure_ascii=False)};"
            "var out=cases.map(function(c){return VV.matchAnswer(c[0],c[1]).idx;});"
            "var out2=sp.map(function(c){var t=VV.speechify(c[0],false);return [t, c[1].every(function(w){return t.indexOf(w)>-1;})];});"
            "var RESULT=JSON.stringify({m:out,s:out2});")


def phase_voice():
    P = "5. Voice engine"
    print(f"\n{P}")
    res = None
    node = shutil.which("node")
    if node:
        prog = js_voice_program() + "console.log(RESULT);"
        p = subprocess.run([node, "-e", prog], capture_output=True, text=True)
        if p.returncode == 0:
            res = json.loads(p.stdout.strip().splitlines()[-1])
    if res is None:
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw:
                b = pw.chromium.launch()
                pg = b.new_page()
                res = json.loads(pg.evaluate("() => {" + js_voice_program() + "return RESULT;}"))
                b.close()
        except Exception as e:  # noqa
            return skip(P, "Voice matching", f"needs node or playwright ({e.__class__.__name__})")
    for (alts, opts, want), got in zip(VOICE_CASES, res["m"]):
        check(P, f"Heard “{alts[0]}” → {('option ' + 'ABCD'[want]) if want >= 0 else 'no match'}", got == want,
              "" if got == want else f"got {got}")
    for (text, words), (spoken, ok) in zip(SPEECH_CASES, res["s"]):
        check(P, f"Reads “{text}” naturally", ok, spoken)


# ═══════════════════════════════════════════════ 6. UI end-to-end
def phase_ui():
    P = "6. UI end-to-end"
    print(f"\n{P}")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return skip(P, "Browser tests", "pip install playwright")
    tmp = tempfile.mkdtemp(prefix="vvui_")
    qb = os.path.join(tmp, "qb.db")
    subprocess.run([sys.executable, os.path.join(ROOT, "build_question_bank.py"), "--per-chapter", "200", "--db", qb],
                   check=True, stdout=subprocess.DEVNULL)
    port = 5099
    env = dict(os.environ, VV_QBANK=qb, VV_DB=os.path.join(tmp, "s.db"), VV_PORT=str(port), VV_HTTPS_PORT="5098")
    srv = subprocess.Popen([sys.executable, os.path.join(ROOT, "app.py")], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    try:
        import urllib.request
        for _ in range(60):
            try:
                urllib.request.urlopen(base + "/api/health", timeout=1)
                break
            except Exception:  # noqa
                time.sleep(0.25)
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            pg = ctx.new_page()
            errors, external = [], []
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            pg.on("request", lambda r: external.append(r.url) if not r.url.startswith(base) and not r.url.startswith("data:") else None)
            pg.add_init_script("try{localStorage.setItem('vv_prefs',JSON.stringify({autoRead:false,sound:false,rate:1}))}catch(e){}")
            pg.goto(base + "/")
            pg.wait_for_selector("#view-login.active")
            check(P, "Login screen shows", pg.is_visible("#loginBtn"))
            pg.click("#loginBtn")
            check(P, "Empty name shows a friendly message", "नाम" in pg.inner_text("#loginErr"))
            pg.fill("#lname", "UI Test")
            pg.click('.grade-btn[data-g="5"]')
            pg.click('.av-btn[data-av="🐼"]')
            pg.click("#loginBtn")
            pg.wait_for_selector("#subjGrid .subj")
            check(P, "Home shows 6 subject cards", pg.locator("#subjGrid .subj").count() == 6)
            check(P, "Font Baloo 2 loaded (offline)", pg.evaluate("document.fonts.check('700 16px \"Baloo 2\"')"))
            pg.click('.subj[data-s="vigyan"]')
            pg.wait_for_selector("#lessonList .lesson")
            big = pg.evaluate("(()=>{const L=VVApp.S.lessons;let b=0;L.forEach((l,i)=>{if(l.pool_size>L[b].pool_size)b=i});return b})()")
            pg.click(f"#lessonList .lesson >> nth={big}")
            pg.click("#startQuizBtn")
            pg.wait_for_selector("#opts .opt")
            check(P, "Quiz shows question + 4 options + mic + listen button",
                  pg.locator("#opts .opt").count() == 4 and pg.is_visible("#micBtn") and pg.is_visible("#listenBtn"))
            first = pg.evaluate("VVApp.S.quiz.questions.map(q=>q.id)")
            n = len(first)
            for k in range(n):
                ans = pg.evaluate("VVApp.S.quiz.questions[VVApp.S.qi].answer")
                pg.click(f"#opts .opt >> nth={ans if k < n - 2 else (ans + 1) % 4}")
                pg.wait_for_selector("#fb.show")
                if k == 0:
                    check(P, "Correct answer → green + praise sheet", pg.locator("#opts .opt.correct").count() == 1 and
                          "good" in pg.get_attribute("#fb", "class"))
                if k == n - 2:
                    check(P, "Wrong answer → red, right answer shown, hint", pg.locator("#opts .opt.wrong").count() == 1 and
                          "सही जवाब" in pg.inner_text("#fbSub"))
                pg.click("#fbNext")
            pg.wait_for_selector("#view-result.active")
            check(P, f"Result screen: {n - 2}/{n}, 2 stars", f"{n - 2}/{n}" in pg.inner_text("#resScore") and pg.locator("#resStars .on").count() == 2)
            pg.click("#resReviewBtn")
            check(P, f"Answer review lists all {n}", pg.locator("#review .rv").count() == n)
            pg.click("#resRetry")
            pg.wait_for_selector("#opts .opt")
            second = pg.evaluate("VVApp.S.quiz.questions.map(q=>q.id)")
            check(P, "'नए सवाल' gives a different set", not set(first) & set(second))
            pg.evaluate("VVApp.selectAns(VVApp.S.quiz.questions[0].answer,'voice')")
            check(P, "Voice answer path selects option", pg.locator("#opts .opt.correct").count() == 1)
            pg.click("#quitQuiz")
            pg.click("#quitYes")
            pg.click('.bnav button[data-nav="tests"]')
            pg.wait_for_selector("#testGrid .tcard")
            pg.click('#segN button[data-n="10"]')
            pg.click('#segMin button[data-m="5"]')
            pg.click("#megaBtn")
            pg.wait_for_selector("#opts .opt")
            check(P, "Timed test shows countdown", pg.is_visible("#timer") and bool(__import__("re").search(r"[45]:\d\d", pg.inner_text("#timer"))), pg.inner_text("#timer"))
            for _ in range(10):
                pg.click("#opts .opt >> nth=0")
                pg.wait_for_timeout(650)
            pg.wait_for_selector("#view-result.active")
            check(P, "Timed test finishes → result", pg.is_visible("#resPct"))
            pg.click("#resHome")
            pg.click('.bnav button[data-nav="board"]')
            pg.wait_for_selector("#podium .pod")
            check(P, "Leaderboard shows me", "(तुम)" in pg.inner_text("#view-board"))
            pg.click('.bnav button[data-nav="teacher"]')
            for k in "1234":
                pg.click(f'#keypad button[data-k="{k}"]')
            pg.click('#keypad button[data-k="✓"]')
            pg.wait_for_selector("#kpis .kpi")
            check(P, "Teacher PIN opens dashboard", pg.is_visible("#teacherPanel"))
            pg.click("#settingsBtn")
            check(P, "Settings sheet opens", pg.is_visible("#sheet .tog"))
            pg.click("#logoutBtn")
            pg.wait_for_selector("#view-login.active")
            check(P, "Logout returns to login", True)
            check(P, "100% offline: no request leaves the Raspberry Pi", not external, ", ".join(external[:3]))
            real_err = [e for e in errors if "favicon" not in e]
            check(P, "No JavaScript errors", not real_err, "; ".join(real_err[:3]))
            b.close()
    except Exception as ex:  # noqa
        check(P, "UI phase crashed", False, repr(ex)[:300])
        traceback.print_exc()
    finally:
        srv.terminate()
        shutil.rmtree(tmp, ignore_errors=True)


# ═══════════════════════════════════════════════ 7. speed
def phase_speed():
    P = "7. Speed"
    print(f"\n{P}")
    import sqlite3
    from database import qbank
    if not os.path.exists(REAL_QBANK):
        return skip(P, "Speed", "question bank missing")
    q = qbank.connect(REAL_QBANK)
    s = sqlite3.connect(":memory:")
    s.row_factory = sqlite3.Row
    qbank.init_student_tables(s)
    total = q.execute("SELECT SUM(q_count) FROM chapters").fetchone()[0]
    big = q.execute("SELECT id FROM chapters ORDER BY q_count DESC LIMIT 1").fetchone()[0]
    g = [r[0] for r in q.execute("SELECT id FROM chapters WHERE class_grade=6 AND q_count>0")]
    t = time.perf_counter()
    for i in range(30):
        qs = qbank.pick_questions(q, s, 1, [big], 10)
        qbank.mark_seen(s, 1, qs)
    a = (time.perf_counter() - t) / 30 * 1000
    t = time.perf_counter()
    for _ in range(20):
        qbank.pick_questions(q, s, 1, g, 20)
    b = (time.perf_counter() - t) / 20 * 1000
    check(P, "Chapter quiz (10 Qs) loads fast", a < 300, f"{a:.1f} ms average · bank {total:,} questions (RPi ≈ 4–6× slower)")
    check(P, "Mega test (20 Qs from all chapters) loads fast", b < 800, f"{b:.1f} ms average")
    q.close()


def write_report(dur):
    ok = sum(1 for r in RESULTS if r[2] is True)
    bad = sum(1 for r in RESULTS if r[2] is False)
    sk = sum(1 for r in RESULTS if r[2] is None)
    lines = ["# VidyaVoice v4 — Test Report", "",
             f"Run: {time.strftime('%Y-%m-%d %H:%M')} · Duration: {dur:.0f}s · **{ok} passed, {bad} failed, {sk} skipped**", ""]
    cur = None
    for ph, name, st, det in RESULTS:
        if ph != cur:
            lines += ["", f"## {ph}", "", "| | Check | Detail |", "|---|---|---|"]
            cur = ph
        icon = "✅" if st else ("⏭️" if st is None else "❌")
        lines.append(f"| {icon} | {name} | {det.replace('|', '/')} |")
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    with open(os.path.join(ROOT, "docs", "TEST_REPORT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return ok, bad, sk


def main():
    t0 = time.time()
    print("🧪 VidyaVoice v4 — test suite" + (" (quick)" if QUICK else ""))
    for ph in (phase_generators, phase_database, phase_randomness, phase_api, phase_voice, phase_ui, phase_speed):
        try:
            ph()
        except Exception as e:  # noqa
            check(ph.__name__, "phase crashed", False, repr(e))
            traceback.print_exc()
    ok, bad, sk = write_report(time.time() - t0)
    print(f"\n{'✅ ALL TESTS PASSED' if not bad else '❌ SOME TESTS FAILED'} — {ok} passed, {bad} failed, {sk} skipped "
          f"({time.time() - t0:.0f}s)\n📄 Report: docs/TEST_REPORT.md")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
