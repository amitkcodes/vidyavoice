#!/usr/bin/env python3
"""
Build / grow the VidyaVoice offline question bank (data/question_bank.db).

Examples
  python3 build_question_bank.py                     # default: up to 3000 Qs per chapter
  python3 build_question_bank.py --per-chapter 20000 # much bigger bank
  python3 build_question_bank.py --per-chapter 0     # MAX: keep going until each chapter saturates
  python3 build_question_bank.py --classes 3 4 --per-chapter 50000
  python3 build_question_bank.py --max-size-gb 14    # stop safely before 14 GB

Running it again is safe: it only ADDS new unique questions.
Teacher / CSV questions are never touched.
"""
import argparse
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from database import qbank  # noqa: E402
from generators import ALL_CHAPTERS, SUBJECTS  # noqa: E402

BASE = os.path.dirname(os.path.abspath(__file__))
LEGACY_MAP = {"g1": [1, 2], "g2": [1, 2], "g3": [3, 4], "v1": [3, 4, 5], "v2": [4, 5, 6],
              "h1": [1, 2], "h2": [1, 2], "e1": [1, 2], "e2": [1, 2]}
MAX_PER_CHAPTER = 500000


def import_legacy(conn):
    path = os.path.join(BASE, "data", "content.json")
    if not os.path.exists(path):
        return 0
    with open(path, encoding="utf-8") as f:
        content = json.load(f)
    added = 0
    for skey, sub in content.get("subjects", {}).items():
        for les in sub.get("lessons", []):
            for grade in LEGACY_MAP.get(les["id"], [3]):
                cid = qbank.get_or_create_chapter(conn, grade, skey, "legacy_" + les["id"], "⭐ " + les["title"],
                                                  les.get("level", 1), les.get("content", ""),
                                                  les.get("example_visual", ""))
                for q in les.get("question_pool", les.get("quiz", [])):
                    try:
                        if qbank.insert_question(conn, cid, q["q"], q["options"], int(q["answer"]), q.get("hint", ""),
                                                 q.get("spoken_q", ""), 1, "legacy"):
                            added += 1
                    except ValueError:
                        pass
    conn.commit()
    return added


def build_chapter(conn, ch, target, seed, patience):
    cid = qbank.get_or_create_chapter(conn, ch["class"], ch["subject"], ch["key"], ch["title"], ch["level"],
                                      ch["content"], ch["visual"])
    have = conn.execute("SELECT COUNT(*) FROM questions WHERE chapter_id=? AND source='auto'", (cid,)).fetchone()[0]
    goal = min(target or MAX_PER_CHAPTER, ch.get("cap") or MAX_PER_CHAPTER)
    if have >= goal:
        return cid, 0, have
    rng = random.Random(f"{seed}-{ch['key']}-{have}")
    seen = {r[0] for r in conn.execute("SELECT qhash FROM questions WHERE chapter_id=?", (cid,))}
    batch, added, misses, attempts = [], 0, 0, 0
    need = goal - have
    while added + len(batch) < need and misses < patience:
        attempts += 1
        try:
            q = ch["gen"](rng)
        except Exception as e:  # a generator bug must never stop the build
            misses += 1
            if misses == 1:
                print(f"   ! {ch['key']}: {e!r}")
            continue
        if not q or qbank.validate(q["q"], q["options"], q["answer"]):
            misses += 1
            continue
        h = qbank.qhash(q.get("uniq", q["q"]))
        if h in seen:
            misses += 1
            continue
        misses = 0
        seen.add(h)
        batch.append(q)
        if len(batch) >= 5000:
            added += qbank.insert_many(conn, cid, batch)
            conn.commit()
            batch = []
    if batch:
        added += qbank.insert_many(conn, cid, batch)
    conn.commit()
    return cid, added, have + added


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--per-chapter", type=int, default=20000, help="target questions per chapter (0 = maximum)")
    ap.add_argument("--db", default=qbank.QBANK_PATH)
    ap.add_argument("--classes", type=int, nargs="*", default=[1, 2, 3, 4, 5, 6])
    ap.add_argument("--subjects", nargs="*", default=None, help="e.g. ganit tark english")
    ap.add_argument("--seed", default="vidyavoice")
    ap.add_argument("--patience", type=int, default=600, help="stop a chapter after N duplicates in a row")
    ap.add_argument("--max-size-gb", type=float, default=14.0)
    a = ap.parse_args()

    t0 = time.time()
    conn = qbank.connect(a.db)
    qbank.init_schema(conn)
    qbank.upsert_subjects(conn, SUBJECTS)
    print(f"📚 Question bank: {a.db}")
    n_leg = import_legacy(conn)
    if n_leg:
        print(f"   + {n_leg} original (content.json) questions imported")

    subs = [qbank.subject_key(s) for s in a.subjects] if a.subjects else None
    chapters = [c for c in ALL_CHAPTERS if c["class"] in a.classes and (not subs or c["subject"] in subs)]
    total_added = 0
    for i, ch in enumerate(chapters, 1):
        if os.path.exists(a.db) and os.path.getsize(a.db) / 1e9 > a.max_size_gb:
            print(f"⚠️  Size limit {a.max_size_gb} GB reached — stopping safely.")
            break
        cid, added, have = build_chapter(conn, ch, a.per_chapter, a.seed, a.patience)
        total_added += added
        print(f"[{i:3}/{len(chapters)}] Class {ch['class']} {ch['subject']:9} {ch['key']:16} +{added:<7} = {have}")
    qbank.refresh_counts(conn)
    conn.execute("PRAGMA optimize")
    conn.commit()
    total = conn.execute("SELECT COUNT(*) FROM questions WHERE active=1").fetchone()[0]
    conn.close()
    size = os.path.getsize(a.db) / 1e6
    print(f"\n✅ Added {total_added} new questions. Total active questions: {total:,}")
    print(f"   DB size: {size:.1f} MB   time: {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
