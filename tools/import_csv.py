#!/usr/bin/env python3
"""
Import teacher questions from a CSV file into the offline question bank.

CSV columns (first row = header, UTF-8, Excel "CSV UTF-8" works):
  class,subject,chapter,question,option_a,option_b,option_c,option_d,answer,hint,difficulty,spoken_q

  class      : 1-6
  subject    : maths/ganit, science/evs/vigyan, hindi, english, reasoning/tark, activity/gk/gatividhi
  chapter    : an existing chapter key/title (e.g. c3_add) OR any new name (a new chapter is created)
  answer     : A/B/C/D  or 1-4  or the exact text of the correct option
  difficulty : 1 (easy) / 2 / 3 (hard)   — optional
  hint, spoken_q : optional

Usage:  python3 tools/import_csv.py my_questions.csv
"""
import csv
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import qbank  # noqa: E402


def import_rows(conn, text, source="csv"):
    reader = csv.DictReader(io.StringIO(text.lstrip("\ufeff")))
    added, dup, errors, touched = 0, 0, [], set()
    for n, row in enumerate(reader, start=2):
        row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
        try:
            grade = int(row.get("class") or row.get("class_grade") or 0)
            if not 1 <= grade <= 6:
                raise ValueError("class must be 1-6")
            subj = qbank.subject_key(row.get("subject", ""))
            opts = [row.get("option_a", ""), row.get("option_b", ""), row.get("option_c", ""), row.get("option_d", "")]
            ans = qbank.parse_answer(row.get("answer", ""), opts)
            cid = qbank.chapter_for_import(conn, grade, subj, row.get("chapter", ""))
            new = qbank.insert_question(conn, cid, row.get("question", ""), opts, ans, row.get("hint", ""),
                                        row.get("spoken_q", ""), int(row.get("difficulty") or 1), source)
            touched.add(cid)
            if new:
                added += 1
            else:
                dup += 1
        except Exception as e:
            errors.append(f"Row {n}: {e}")
    conn.commit()
    for cid in touched:
        qbank.refresh_counts(conn, cid)
    return {"added": added, "duplicates": dup, "errors": errors[:50], "error_count": len(errors)}


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8-sig") as f:
        text = f.read()
    conn = qbank.connect()
    qbank.init_schema(conn)
    r = import_rows(conn, text)
    print(f"✅ Added: {r['added']}   Duplicates skipped: {r['duplicates']}   Errors: {r['error_count']}")
    for e in r["errors"]:
        print("   ", e)


if __name__ == "__main__":
    main()
