#!/usr/bin/env python3
"""Seed DEMO students + quiz history (for screenshots / classroom demo only).
Usage: python3 tests/seed_demo.py [http://localhost:5000]"""
import json
import random
import sqlite3
import sys
import os
import urllib.request
from http.cookiejar import CookieJar

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5000"
DB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "vidyavoice.db")
KIDS = [("Aarav", 4, "🐯", 0.9), ("Meera", 4, "🦄", 0.85), ("Kabir", 4, "🐼", 0.7), ("Sana", 4, "🐧", 0.75),
        ("Rohan", 4, "🐵", 0.6), ("Anaya", 4, "🦉", 0.55), ("Ishaan", 3, "🐸", 0.8), ("Diya", 5, "🦚", 0.9),
        ("Vihaan", 5, "🐨", 0.65), ("Zoya", 2, "🐘", 0.7)]


def client():
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))

    def call(path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(BASE + path, data=data, headers={"Content-Type": "application/json"})
        return json.loads(op.open(req).read())
    return call


def play(call, grade, skill, rounds, rng):
    subs = call("/api/subjects")
    for _ in range(rounds):
        s = rng.choice(subs)["key"]
        les = call(f"/api/lessons/{s}")["lessons"]
        ch = rng.choice(les)
        qs = call(f"/api/quiz/{ch['id']}?n=10")["questions"]
        ans = [{"id": q["id"], "correct": rng.random() < skill} for q in qs]
        call("/api/submit", {"lesson_id": str(ch["id"]), "subject": s, "score": sum(a["correct"] for a in ans),
                             "total": len(ans), "answers": ans, "mode": "practice", "time_taken": rng.randint(60, 240)})


def main():
    rng = random.Random(7)
    for name, g, av, skill in KIDS:
        call = client()
        call("/api/register", {"name": name, "grade": g, "avatar": av})
        play(call, g, skill, rng.randint(3, 8), rng)
    # main demo student with a few days of history (streak)
    call = client()
    call("/api/register", {"name": "Priya", "grade": 4, "avatar": "🦊"})
    play(call, 4, 0.8, 6, rng)
    c = sqlite3.connect(DB)
    sid = c.execute("SELECT id FROM students WHERE name='Priya' AND class_grade=4").fetchone()[0]
    ids = [r[0] for r in c.execute("SELECT id FROM progress WHERE student_id=? ORDER BY id", (sid,))]
    for k, pid in enumerate(ids[:4]):   # spread 4 of them over the previous days -> 🔥 streak
        c.execute("UPDATE progress SET completed_at=datetime('now','localtime',?) WHERE id=?", (f"-{4 - k} day", pid))
    c.commit()
    print("✅ demo data seeded")


if __name__ == "__main__":
    main()
