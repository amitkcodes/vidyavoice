#!/usr/bin/env python3
"""
VidyaVoice load test — how many students can use the portal at the same time?

Each virtual student behaves like a real child on a phone:
  open page (html, css, js, font) → login → home → open subject → take a 10-question quiz
  (thinks a few seconds per question) → submit → back to home → next quiz …

Usage (run it on the Pi itself, or on a laptop connected to the Pi's WiFi):
  python3 tools/load_test.py --students 30                       # 30 students, real speed, 60 s
  python3 tools/load_test.py --students 30 50 80 --duration 90    # several rounds
  python3 tools/load_test.py --students 100 --think 0.5           # stress test (12× faster than real children)
  python3 tools/load_test.py --url http://10.42.0.1:5000 --students 40

Read the result: if "p95" stays under ~1000 ms and errors are 0, that many students run smoothly.
"""
import argparse
import http.client
import json
import random
import statistics
import threading
import time
import urllib.parse
import uuid

LOCK = threading.Lock()


class Student:
    def __init__(self, base, idx, think, stats, stop, grade):
        u = urllib.parse.urlparse(base)
        self.host, self.port = u.hostname, u.port or 80
        self.idx, self.think, self.stats, self.stop, self.grade = idx, think, stats, stop, grade
        self.cookie = ""
        self.conn = None
        self.rng = random.Random(idx)

    def req(self, method, path, body=None, kind=None):
        t = time.perf_counter()
        ok, data = False, None
        for attempt in range(2):
            try:
                if self.conn is None:
                    self.conn = http.client.HTTPConnection(self.host, self.port, timeout=30)
                h = {"Cookie": self.cookie} if self.cookie else {}
                payload = None
                if body is not None:
                    payload = json.dumps(body)
                    h["Content-Type"] = "application/json"
                self.conn.request(method, path, body=payload, headers=h)
                r = self.conn.getresponse()
                raw = r.read()
                sc = r.getheader("Set-Cookie")
                if sc:
                    self.cookie = sc.split(";")[0]
                ok = r.status < 400
                if raw[:1] in (b"{", b"["):
                    data = json.loads(raw)
                break
            except Exception:  # noqa — reconnect once
                self.conn = None
                if attempt:
                    ok = False
        ms = (time.perf_counter() - t) * 1000
        with LOCK:
            self.stats["lat"].append(ms)
            self.stats["by"].setdefault(kind or path.split("?")[0].rsplit("/", 1)[0], []).append(ms)
            if not ok:
                self.stats["err"] += 1
        return data if ok else None

    def sleep(self, s):
        end = time.time() + s
        while time.time() < end and not self.stop.is_set():
            time.sleep(max(0, min(0.2, end - time.time())))

    def run(self):
        self.sleep(self.rng.random() * 5)          # children do not all click at the same millisecond
        for p in ("/", "/static/css/app.css", "/static/js/voice.js", "/static/js/app.js",
                  "/static/fonts/baloo-2-devanagari-700-normal.woff2", "/api/config", "/api/me"):
            self.req("GET", p, kind="page load")
        me = self.req("POST", "/api/register", {"name": f"LT-{uuid.uuid4().hex[:8]}", "grade": self.grade,
                                                "avatar": "🦁"}, kind="login")
        if not me:
            return
        subs = self.req("GET", "/api/subjects", kind="home") or []
        self.req("GET", "/api/me", kind="home")
        while not self.stop.is_set() and subs:
            s = self.rng.choice(subs)["key"]
            les = (self.req("GET", f"/api/lessons/{s}", kind="lessons") or {}).get("lessons") or []
            if not les:
                continue
            if self.rng.random() < 0.2:
                q = self.req("GET", f"/api/test/{s}?n=20&minutes=10", kind="quiz/test") or {}
            else:
                q = self.req("GET", f"/api/quiz/{self.rng.choice(les)['id']}?n=10", kind="quiz/test") or {}
            qs = q.get("questions") or []
            self.sleep(self.think * len(qs))           # child reads, listens and answers
            if self.stop.is_set():
                break
            ans = [{"id": x["id"], "correct": self.rng.random() < 0.7} for x in qs]
            self.req("POST", "/api/submit", {"lesson_id": str(q.get("lesson_id")), "subject": s,
                                             "score": sum(a["correct"] for a in ans), "total": max(1, len(ans)),
                                             "answers": ans, "mode": q.get("mode", "practice"), "time_taken": 60},
                     kind="submit")
            self.req("GET", "/api/me", kind="home")
            self.req("GET", "/api/leaderboard?grade=%d" % self.grade, kind="leaderboard")


def pct(v, p):
    if not v:
        return 0
    v = sorted(v)
    return v[min(len(v) - 1, int(len(v) * p / 100))]


def round_(base, n, duration, think):
    stats = {"lat": [], "by": {}, "err": 0}
    stop = threading.Event()
    ths = [threading.Thread(target=Student(base, i, think, stats, stop, 1 + i % 6).run, daemon=True) for i in range(n)]
    t0 = time.time()
    for t in ths:
        t.start()
    time.sleep(duration)
    stop.set()
    for t in ths:
        t.join(timeout=35)
    el = time.time() - t0
    lat = stats["lat"]
    return {"students": n, "requests": len(lat), "rps": len(lat) / el, "errors": stats["err"],
            "p50": pct(lat, 50), "p95": pct(lat, 95), "p99": pct(lat, 99), "max": max(lat) if lat else 0,
            "by": {k: (round(statistics.median(v)), round(pct(v, 95))) for k, v in stats["by"].items()}}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default="http://127.0.0.1:5000")
    ap.add_argument("--students", type=int, nargs="+", default=[10, 20, 40])
    ap.add_argument("--duration", type=int, default=60, help="seconds per round")
    ap.add_argument("--think", type=float, default=6.0, help="seconds a child spends per question (real ≈ 6)")
    ap.add_argument("--json", help="save results to this file")
    a = ap.parse_args()
    print(f"🧪 Load test on {a.url} · think {a.think}s/question · {a.duration}s per round")
    print(f"{'students':>9} {'req/s':>7} {'p50 ms':>7} {'p95 ms':>7} {'p99 ms':>7} {'errors':>7}  verdict")
    out = []
    for n in a.students:
        r = round_(a.url, n, a.duration, a.think)
        ok = r["errors"] == 0 and r["p95"] < 1000
        verdict = "✅ smooth" if ok else ("⚠️ slow" if r["errors"] == 0 and r["p95"] < 3000 else "❌ overloaded")
        print(f"{n:>9} {r['rps']:>7.1f} {r['p50']:>7.0f} {r['p95']:>7.0f} {r['p99']:>7.0f} {r['errors']:>7}  {verdict}")
        r["verdict"] = verdict
        out.append(r)
        time.sleep(3)
    if a.json:
        with open(a.json, "w") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
