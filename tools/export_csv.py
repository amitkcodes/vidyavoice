#!/usr/bin/env python3
"""
Export questions to CSV (same format as import_csv.py) — for backup or sharing.

Usage:
  python3 tools/export_csv.py backup.csv                  # teacher + csv questions only
  python3 tools/export_csv.py all.csv --all               # everything (can be very large!)
  python3 tools/export_csv.py c4.csv --all --class 4 --subject ganit
"""
import argparse
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import qbank  # noqa: E402

HEADER = ["class", "subject", "chapter", "question", "option_a", "option_b", "option_c", "option_d",
          "answer", "hint", "difficulty", "spoken_q"]


def rows(conn, all_sources=False, grade=None, subject=None):
    sql = """SELECT c.class_grade, c.subject_key, c.chapter_key, c.title, q.* FROM questions q
             JOIN chapters c ON c.id=q.chapter_id WHERE q.active=1"""
    args = []
    if not all_sources:
        sql += " AND q.source IN ('teacher','csv')"
    if grade:
        sql += " AND c.class_grade=?"
        args.append(grade)
    if subject:
        sql += " AND c.subject_key=?"
        args.append(qbank.subject_key(subject))
    for r in conn.execute(sql + " ORDER BY q.id", args):
        o = json.loads(r["options_json"])
        chap = r["title"] if r["chapter_key"].startswith("t_") else r["chapter_key"]
        yield [r["class_grade"], r["subject_key"], chap, r["q"], *o, "ABCD"[r["answer"]], r["hint"],
               r["difficulty"], r["spoken_q"]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--class", dest="grade", type=int)
    ap.add_argument("--subject")
    a = ap.parse_args()
    conn = qbank.connect()
    n = 0
    with open(a.out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        for row in rows(conn, a.all, a.grade, a.subject):
            w.writerow(row)
            n += 1
    print(f"✅ Exported {n} questions to {a.out}")


if __name__ == "__main__":
    main()
