#!/usr/bin/env python3
"""Show how many questions are in the bank, per class and subject."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import qbank  # noqa: E402

conn = qbank.connect()
subs = [r["key"] for r in conn.execute("SELECT key FROM subjects ORDER BY sort")]
print("Class " + "".join(f"{s:>11}" for s in subs) + f"{'TOTAL':>12}")
grand = 0
for g in range(1, 7):
    vals = []
    for s in subs:
        v = conn.execute("SELECT COALESCE(SUM(q_count),0) FROM chapters WHERE class_grade=? AND subject_key=?",
                         (g, s)).fetchone()[0]
        vals.append(v)
    grand += sum(vals)
    print(f"{g:>5} " + "".join(f"{v:>11,}" for v in vals) + f"{sum(vals):>12,}")
print(f"\nTotal active questions: {grand:,}")
print(f"Chapters: {conn.execute('SELECT COUNT(*) FROM chapters').fetchone()[0]}")
by_src = conn.execute("SELECT source, COUNT(*) FROM questions GROUP BY source").fetchall()
print("By source: " + ", ".join(f"{r[0]}={r[1]:,}" for r in by_src))
print(f"DB file: {qbank.QBANK_PATH}  ({os.path.getsize(qbank.QBANK_PATH) / 1e6:.1f} MB)")
