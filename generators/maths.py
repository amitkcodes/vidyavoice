"""गणित (Maths) — procedural generators, Class 1–6. Pools are practically unlimited."""
from fractions import Fraction
from math import gcd
from .common import (mcq, near_numbers, NAMES, ITEMS, EMOJI_COUNT, HINDI_NUM, DAYS_HI,
                     MONTHS_HI, MONTH_DAYS, chapter)

S = "ganit"


def mix(*weighted):
    """mix((gen, weight), ...) -> generator picking one sub-generator."""
    gens = [g for g, _ in weighted]
    ws = [w for _, w in weighted]

    def g(rng):
        return rng.choices(gens, weights=ws, k=1)[0](rng)
    return g


def indian(n):
    """Indian digit grouping: 1234567 -> 12,34,567"""
    s = str(abs(n))
    if len(s) <= 3:
        out = s
    else:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        out = ",".join(parts) + "," + tail
    return ("-" if n < 0 else "") + out


def diff_of(n, a, b):
    return 1 if n < a else (2 if n < b else 3)


# ─────────────────────────── counting & numbers ───────────────────────────
def g_count(maxn):
    def g(rng):
        n = rng.randint(1, maxn)
        e = rng.choice(EMOJI_COUNT)
        return mcq(f"गिनो, कितने {e} हैं?\n{e * n}", n, near_numbers(n, rng, 3),
                   hint="एक-एक करके उंगली रखकर गिनो", spoken="Gino, kitne hain?",
                   diff=diff_of(n, 8, 15), rng=rng)
    return g


def g_after_before(lo, hi):
    def g(rng):
        n = rng.randint(lo + 1, hi - 1)
        t = rng.randint(0, 2)
        if t == 0:
            return mcq(f"{n} के बाद कौन सी संख्या आती है?", n + 1, near_numbers(n + 1, rng, 3) + [n - 1],
                       hint="बाद वाली संख्या = एक ज़्यादा", diff=diff_of(n, 20, 60), rng=rng)
        if t == 1:
            return mcq(f"{n} से पहले कौन सी संख्या आती है?", n - 1, near_numbers(n - 1, rng, 3) + [n + 1],
                       hint="पहले वाली संख्या = एक कम", diff=diff_of(n, 20, 60), rng=rng)
        return mcq(f"{n - 1} और {n + 1} के बीच कौन सी संख्या है?", n, near_numbers(n, rng, 3),
                   hint="बीच वाली संख्या दोनों के बीच आती है", diff=diff_of(n, 20, 60), rng=rng)
    return g


def g_compare(lo, hi):
    def g(rng):
        nums = rng.sample(range(lo, hi + 1), 4)
        big = rng.random() < 0.5
        ans = max(nums) if big else min(nums)
        word = "सबसे बड़ी" if big else "सबसे छोटी"
        r = mcq(f"इनमें से {word} संख्या कौन सी है?", ans, [x for x in nums if x != ans],
                hint="पहले अंकों की गिनती देखो, फिर बाएँ से अंक मिलाओ", diff=diff_of(hi, 50, 1000), rng=rng)
        if r:
            r["uniq"] = r["q"] + "|" + ",".join(sorted(map(str, nums)))
        return r
    return g


def g_num_name(hi):
    def g(rng):
        n = rng.randint(1, hi)
        if rng.random() < 0.5:
            return mcq(f"'{HINDI_NUM[n]}' को अंकों में लिखो", n, near_numbers(n, rng, 5),
                       hint="संख्या का नाम ध्यान से पढ़ो", diff=diff_of(n, 20, 60), rng=rng)
        return mcq(f"{n} को शब्दों में कैसे लिखेंगे?", HINDI_NUM[n],
                   [HINDI_NUM[x] for x in near_numbers(n, rng, 5) if 0 < x <= 100],
                   hint="गिनती याद करो", diff=diff_of(n, 20, 60), rng=rng)
    return g


def g_place_value(digits):
    names3 = {0: "इकाई (Ones)", 1: "दहाई (Tens)", 2: "सैकड़ा (Hundreds)", 3: "हज़ार (Thousands)",
              4: "दस हज़ार", 5: "लाख", 6: "दस लाख"}

    def g(rng):
        n = rng.randint(10 ** (digits - 1), 10 ** digits - 1)
        s = str(n)
        pos = rng.randint(0, digits - 1)          # from right
        d = int(s[-1 - pos])
        t = rng.randint(0, 2)
        if t == 0:
            return mcq(f"{indian(n)} में {names3[pos]} का अंक कौन सा है?", d,
                       [int(c) for c in s if int(c) != d] + list(range(10)),
                       hint="दाएँ से गिनो: इकाई, दहाई, सैकड़ा…", diff=min(3, digits - 1), rng=rng)
        if t == 1 and d != 0 and s.count(str(d)) == 1:
            pv = d * 10 ** pos
            wrong = [d, d * 10 ** (pos + 1), d * 10 ** max(0, pos - 1), pv + 10 ** pos]
            return mcq(f"{indian(n)} में अंक {d} का स्थानीय मान (place value) क्या है?", indian(pv),
                       [indian(w) for w in wrong], hint="अंक × उसके स्थान का मान",
                       diff=min(3, digits - 1), rng=rng)
        parts = [int(c) * 10 ** (digits - 1 - i) for i, c in enumerate(s) if c != "0"]
        return mcq(" + ".join(indian(p) for p in parts) + " = ?", indian(n),
                   [indian(x) for x in near_numbers(n, rng, 10 ** max(1, digits - 2))],
                   hint="सभी भागों को जोड़ो (विस्तारित रूप)", diff=min(3, digits - 1), rng=rng)
    return g


def g_even_odd(hi):
    def g(rng):
        even = rng.random() < 0.5
        pool_r = [x for x in range(1, hi) if (x % 2 == 0) == even]
        pool_w = [x for x in range(1, hi) if (x % 2 == 0) != even]
        right = rng.choice(pool_r)
        word = "सम (Even)" if even else "विषम (Odd)"
        r = mcq(f"इनमें से कौन सी संख्या {word} है?", right, rng.sample(pool_w, 5),
                hint="इकाई का अंक 0,2,4,6,8 हो तो सम, वरना विषम", diff=1, rng=rng)
        if r:
            r["uniq"] = r["q"] + "|" + ",".join(sorted(r["options"]))
        return r
    return g


def g_rounding(digits, to):
    def g(rng):
        n = rng.randint(10 ** (digits - 1), 10 ** digits - 1)
        r_ = int((n + to // 2) // to * to)
        return mcq(f"{indian(n)} को निकटतम {indian(to)} में round करो", indian(r_),
                   [indian(r_ - to), indian(r_ + to), indian(n // to * to if n // to * to != r_ else r_ + 2 * to),
                    indian(r_ - 2 * to)],
                   hint=f"देखो संख्या किस {indian(to)} के ज़्यादा पास है", diff=2, rng=rng)
    return g


# ─────────────────────────── operations ───────────────────────────
def g_add(lo, hi, words=True, terms=2):
    def g(rng):
        nums = [rng.randint(lo, hi) for _ in range(terms)]
        s = sum(nums)
        d = diff_of(s, hi * 0.6, hi * 1.3)
        if words and terms == 2 and rng.random() < 0.35:
            name = rng.choice(NAMES)
            item, e = rng.choice(ITEMS)
            a, b = nums
            return mcq(f"{name} के पास {a} {item} थे। उसे {b} {item} और मिले। अब कुल कितने {item} हैं? {e}",
                       s, near_numbers(s, rng), hint="'कुल' का मतलब जोड़ो", diff=d, rng=rng)
        q = " + ".join(map(str, nums)) + " = ?"
        return mcq(q, s, near_numbers(s, rng), hint="इकाई से शुरू करो, हासिल (carry) मत भूलो",
                   spoken=" aur ".join(map(str, nums)) + " ka jod", diff=d, rng=rng)
    return g


def g_sub(lo, hi, words=True):
    def g(rng):
        a = rng.randint(lo, hi)
        b = rng.randint(max(0, lo // 3), a)
        r = a - b
        d = diff_of(a, hi * 0.5, hi * 0.9)
        if words and rng.random() < 0.35:
            name = rng.choice(NAMES)
            item, e = rng.choice(ITEMS)
            return mcq(f"{name} के पास {a} {item} थे। उसने {b} {item} दोस्त को दे दिए। अब कितने बचे? {e}",
                       r, near_numbers(r, rng), hint="'बचे' का मतलब घटाओ", diff=d, rng=rng)
        return mcq(f"{a} - {b} = ?", r, near_numbers(r, rng) + [a + b],
                   hint="बड़ी संख्या में से छोटी घटाओ, उधार लेना याद रखो",
                   spoken=f"{a} mein se {b} ghatao", diff=d, rng=rng)
    return g


def g_mul(alo, ahi, blo, bhi, words=True):
    def g(rng):
        a, b = rng.randint(alo, ahi), rng.randint(blo, bhi)
        p = a * b
        d = diff_of(p, 30, 300)
        if words and rng.random() < 0.3:
            item, e = rng.choice(ITEMS)
            return mcq(f"एक डिब्बे में {a} {item} हैं। ऐसे {b} डिब्बों में कुल कितने {item} होंगे? {e}",
                       p, near_numbers(p, rng, a) + [a + b], hint=f"{a} × {b} करो", diff=d, rng=rng)
        return mcq(f"{a} × {b} = ?", p, near_numbers(p, rng, a) + [a + b, p + a, p - b],
                   hint=f"{a} का पहाड़ा {b} बार", spoken=f"{a} guna {b}", diff=d, rng=rng)
    return g


def g_div(qlo, qhi, dlo, dhi, words=True):
    def g(rng):
        d_, q_ = rng.randint(dlo, dhi), rng.randint(qlo, qhi)
        n = d_ * q_
        df = diff_of(n, 40, 400)
        if words and rng.random() < 0.35:
            item, e = rng.choice(ITEMS)
            return mcq(f"{n} {item} को {d_} बच्चों में बराबर बाँटो। हर बच्चे को कितने मिलेंगे? {e}",
                       q_, near_numbers(q_, rng, 3) + [n - d_], hint="बराबर बाँटना = भाग देना", diff=df, rng=rng)
        return mcq(f"{n} ÷ {d_} = ?", q_, near_numbers(q_, rng, 3) + [d_],
                   hint=f"{d_} का कौन सा गुणा {n} देता है?", spoken=f"{n} bhaag {d_}", diff=df, rng=rng)
    return g


def g_remainder(rng):
    d_ = rng.randint(3, 12)
    n = rng.randint(d_ + 1, d_ * 12)
    if n % d_ == 0:
        n += 1
    q_, r_ = divmod(n, d_)
    if rng.random() < 0.5:
        return mcq(f"{n} ÷ {d_} करने पर शेषफल (remainder) कितना होगा?", r_,
                   [x for x in range(d_ + 2) if x != r_] + [q_], hint="शेषफल हमेशा भाजक से छोटा होता है",
                   diff=2, rng=rng)
    return mcq(f"{n} ÷ {d_} करने पर भागफल (quotient) कितना होगा?", q_, near_numbers(q_, rng, 3) + [r_],
               hint=f"{d_} × ? , {n} के सबसे पास", diff=2, rng=rng)


# ─────────────────────────── money & measurement ───────────────────────────
def g_money_sum(coins):
    def g(rng):
        k = rng.randint(2, 3)
        vals = [rng.choice(coins) for _ in range(k)]
        s = sum(vals)
        return mcq(" + ".join(f"₹{v}" for v in vals) + " = कितने रुपये?", f"₹{s}",
                   [f"₹{x}" for x in near_numbers(s, rng, 5)], hint="सभी सिक्के/नोट जोड़ो",
                   diff=diff_of(s, 20, 200), rng=rng)
    return g


def g_money_change(maxp, notes):
    def g(rng):
        paid = rng.choice(notes)
        price = rng.randint(1, min(maxp, paid - 1))
        name = rng.choice(NAMES)
        ch = paid - price
        return mcq(f"{name} ने ₹{price} का सामान खरीदा और ₹{paid} का नोट दिया। कितने रुपये वापस मिलेंगे?",
                   f"₹{ch}", [f"₹{x}" for x in near_numbers(ch, rng, 5)] + [f"₹{price + paid}"],
                   hint="दिए गए पैसे − सामान की कीमत", diff=diff_of(paid, 50, 500), rng=rng)
    return g


def g_money_cost(rng):
    n, p = rng.randint(2, 12), rng.randint(3, 60)
    item = rng.choice(["पेन", "कॉपी", "केला", "गुब्बारा", "पेंसिल", "रबर", "आम"])
    m = rng.randint(2, 15)
    if m == n:
        m += 1
    return mcq(f"{n} {item} की कीमत ₹{n * p} है। {m} {item} की कीमत कितनी होगी?", f"₹{m * p}",
               [f"₹{x}" for x in near_numbers(m * p, rng, p)] + [f"₹{n * p + m}"],
               hint="पहले 1 की कीमत निकालो (ऐकिक नियम)", diff=2, rng=rng)


def g_measure(rng):
    t = rng.randint(0, 4)
    if t == 0:
        m = rng.randint(1, 20)
        return mcq(f"{m} मीटर = कितने सेंटीमीटर?", m * 100, [m * 10, m * 1000, m * 100 + 10, m + 100],
                   hint="1 मीटर = 100 सेंटीमीटर", diff=1, rng=rng)
    if t == 1:
        k = rng.randint(1, 15)
        return mcq(f"{k} किलोग्राम = कितने ग्राम?", k * 1000, [k * 100, k * 10, k * 1000 + 100, k * 10000],
                   hint="1 किलोग्राम = 1000 ग्राम", diff=1, rng=rng)
    if t == 2:
        l_ = rng.randint(1, 15)
        return mcq(f"{l_} लीटर = कितने मिलीलीटर?", l_ * 1000, [l_ * 100, l_ * 10, l_ * 1000 + 500, l_ * 10000],
                   hint="1 लीटर = 1000 मिलीलीटर", diff=1, rng=rng)
    if t == 3:
        km = rng.randint(1, 20)
        return mcq(f"{km} किलोमीटर = कितने मीटर?", km * 1000, [km * 100, km * 10, km * 10000, km * 1000 + 100],
                   hint="1 किलोमीटर = 1000 मीटर", diff=2, rng=rng)
    vals = rng.sample(range(5, 99), 4)
    unit = rng.choice(["सेमी", "किग्रा", "लीटर"])
    word = {"सेमी": "सबसे लंबा", "किग्रा": "सबसे भारी", "लीटर": "सबसे ज़्यादा"}[unit]
    ans = max(vals)
    r = mcq(f"इनमें से {word} कौन सा है?", f"{ans} {unit}", [f"{v} {unit}" for v in vals if v != ans],
            hint="सबसे बड़ी संख्या ढूँढो", diff=1, rng=rng)
    if r:
        r["uniq"] = r["q"] + "|" + ",".join(sorted(r["options"]))
    return r


FIXED_SHAPES = [
    ("त्रिभुज (Triangle) में कितनी भुजाएँ होती हैं?", "3", ["4", "5", "0", "6"], "त्रि = तीन"),
    ("वर्ग (Square) में कितनी भुजाएँ होती हैं?", "4", ["3", "5", "6", "0"], "चारों भुजाएँ बराबर"),
    ("आयत (Rectangle) में कितने कोने होते हैं?", "4", ["3", "5", "0", "2"], "दरवाज़े के कोने गिनो"),
    ("वृत्त (Circle) में कितने कोने होते हैं?", "0", ["1", "2", "4", "3"], "गोल चीज़ में कोने नहीं होते"),
    ("गेंद का आकार कैसा होता है?", "गोल", ["त्रिभुज", "वर्ग", "आयत"], "⚽ को देखो"),
    ("समोसे का आकार किस जैसा दिखता है?", "त्रिभुज", ["वृत्त", "वर्ग", "आयत"], "तीन कोने"),
    ("कैरम बोर्ड का आकार कैसा होता है?", "वर्ग", ["वृत्त", "त्रिभुज", "अंडाकार"], "चारों तरफ़ बराबर"),
    ("रोटी का आकार कैसा होता है?", "गोल", ["त्रिभुज", "वर्ग", "आयत"], "🫓 गोल-गोल"),
    ("दरवाज़े का आकार कैसा होता है?", "आयत", ["वृत्त", "त्रिभुज", "गोल"], "लंबा और चौड़ा"),
    ("चूड़ी का आकार कैसा होता है?", "गोल", ["वर्ग", "त्रिभुज", "आयत"], "हाथ में पहनते हैं"),
    ("पंचभुज (Pentagon) में कितनी भुजाएँ होती हैं?", "5", ["4", "6", "3", "8"], "पंच = पाँच"),
    ("षट्भुज (Hexagon) में कितनी भुजाएँ होती हैं?", "6", ["5", "8", "4", "7"], "षट् = छह"),
    ("घन (Cube) के कितने फलक (faces) होते हैं?", "6", ["4", "8", "12", "5"], "पासे 🎲 को देखो"),
    ("घन (Cube) के कितने कोने (vertices) होते हैं?", "8", ["6", "4", "12", "10"], "ऊपर 4, नीचे 4"),
    ("घन (Cube) के कितने किनारे (edges) होते हैं?", "12", ["8", "6", "10", "4"], "ऊपर 4 + नीचे 4 + खड़े 4"),
    ("लड्डू का आकार कैसा होता है?", "गोला (Sphere)", ["घन (Cube)", "शंकु (Cone)", "बेलन (Cylinder)"], "चारों ओर से गोल"),
    ("आइसक्रीम कोन का आकार कैसा होता है?", "शंकु (Cone)", ["गोला (Sphere)", "घन (Cube)", "बेलन (Cylinder)"], "नुकीला सिरा"),
    ("पाइप का आकार कैसा होता है?", "बेलन (Cylinder)", ["शंकु (Cone)", "घन (Cube)", "गोला (Sphere)"], "दोनों ओर गोल मुँह"),
]


def g_fixed(bank, diff=1):
    def g(rng):
        q, c, w, h = rng.choice(bank)
        return mcq(q, c, w, hint=h, diff=diff, rng=rng)
    return g


# ─────────────────────────── time (समय) ───────────────────────────
def hour_name(h):
    return f"{h} बजे"


def g_clock_hour(rng):
    h = rng.randint(1, 12)
    return mcq(f"🕐 घड़ी की छोटी सुई {h} पर और बड़ी सुई 12 पर है। कितने बजे हैं?", hour_name(h),
               [hour_name(x) for x in range(1, 13) if x != h] + ["12 बजे"],
               hint="छोटी सुई घंटा बताती है", diff=1, rng=rng)


def g_clock_half(rng):
    h = rng.randint(1, 12)
    nh = h % 12 + 1
    return mcq(f"🕐 छोटी सुई {h} और {nh} के बीच है, बड़ी सुई 6 पर है। समय क्या है?", f"{h}:30",
               [f"{nh}:30", f"6:{h:02d}", f"{h}:00", f"{h}:06", f"{nh}:00"],
               hint="बड़ी सुई 6 पर = 30 मिनट (साढ़े)", diff=2, rng=rng)


def g_clock_minutes(rng):
    m = rng.randint(1, 11)
    h = rng.randint(1, 12)
    t = rng.random()
    if t < 0.5:
        return mcq(f"🕐 घड़ी की बड़ी सुई {m} पर है। कितने मिनट हुए?", m * 5,
                   [m, m * 10, m * 5 + 5, m * 5 - 5, m + 5], hint="बड़ी सुई का हर अंक = 5 मिनट", diff=2, rng=rng)
    return mcq(f"🕐 छोटी सुई {h} से थोड़ा आगे और बड़ी सुई {m} पर है। समय क्या है?", f"{h}:{m * 5:02d}",
               [f"{m}:{h * 5 % 60:02d}", f"{h}:{m:02d}", f"{h % 12 + 1}:{m * 5:02d}", f"{h}:{(m * 5 + 5) % 60:02d}"],
               hint="छोटी सुई = घंटा, बड़ी सुई × 5 = मिनट", diff=2, rng=rng)


SING = {"घंटे": "घंटा", "सप्ताह": "सप्ताह"}


def g_time_convert(level):
    def g(rng):
        opts = [("घंटे", "मिनट", 60), ("मिनट", "सेकंड", 60), ("दिन", "घंटे", 24),
                ("सप्ताह", "दिन", 7), ("साल", "महीने", 12)]
        if level >= 5:
            opts += [("घंटे", "सेकंड", 3600)]
        a, b, f = rng.choice(opts)
        n = rng.randint(2, 12 if f < 1000 else 3)
        ans = n * f
        return mcq(f"{n} {a} = कितने {b}?", ans, [n * 10, ans + f, ans - f, n + f, n * 100],
                   hint=f"1 {SING.get(a, a)} = {f} {b}", diff=2 if level < 5 else 3, rng=rng)
    return g


def g_duration(rng):
    h1 = rng.randint(6, 16)
    m1 = rng.choice([0, 5, 10, 15, 20, 30, 40, 45])
    dur = rng.randint(20, 240)
    dur -= dur % 5
    end = h1 * 60 + m1 + dur
    h2, m2 = divmod(end, 60)
    H, M = divmod(dur, 60)

    def fmt(h, m):
        return f"{h} घंटे {m} मिनट" if h else f"{m} मिनट"
    name = rng.choice(NAMES)
    act = rng.choice(["पढ़ाई", "खेल", "बाज़ार का काम", "सफ़ाई", "चित्रकारी", "बगीचे का काम"])
    return mcq(f"{name} ने {act} {h1}:{m1:02d} बजे शुरू किया और {h2}:{m2:02d} बजे खत्म किया। कितना समय लगा?",
               fmt(H, M), [fmt(H + 1, M), fmt(H, (M + 10) % 60), fmt(max(0, H - 1), M) if H else fmt(1, M),
                           fmt(H, abs(M - 15)), fmt(H + 1, (M + 30) % 60)],
               hint="पहले पूरे घंटे गिनो, फिर बचे मिनट", diff=3, rng=rng)


def g_day_after(maxn):
    def g(rng):
        i = rng.randint(0, 6)
        n = rng.randint(1, maxn)
        if rng.random() < 0.3 and maxn <= 3:
            return mcq(f"कल {DAYS_HI[i]} था। आज कौन सा दिन है?", DAYS_HI[(i + 1) % 7],
                       [d for d in DAYS_HI], hint="कल के बाद आज", diff=1, rng=rng)
        return mcq(f"आज {DAYS_HI[i]} है। {n} दिन बाद कौन सा दिन होगा?", DAYS_HI[(i + n) % 7],
                   DAYS_HI, hint="7 दिन बाद वही दिन आता है", diff=1 if n <= 3 else (2 if n <= 7 else 3), rng=rng)
    return g


def g_month(rng):
    t = rng.randint(0, 2)
    i = rng.randint(0, 11)
    if t == 0:
        return mcq(f"{MONTHS_HI[i]} के बाद कौन सा महीना आता है?", MONTHS_HI[(i + 1) % 12], MONTHS_HI,
                   hint="जनवरी, फ़रवरी, मार्च… क्रम याद करो", diff=1, rng=rng)
    if t == 1:
        return mcq(f"साल का {i + 1}वाँ महीना कौन सा है?", MONTHS_HI[i], MONTHS_HI,
                   hint="जनवरी पहला महीना है", diff=2, rng=rng)
    extra = " (सामान्य वर्ष में)" if i == 1 else ""
    return mcq(f"{MONTHS_HI[i]} में कितने दिन होते हैं?{extra}", MONTH_DAYS[i], [28, 29, 30, 31, 32],
               hint="मुट्ठी के उभार = 31 दिन वाले महीने", diff=2, rng=rng)


def g_leap(rng):
    def leap(y):
        return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)
    years = [y for y in range(1896, 2100)]
    right = rng.choice([y for y in years if leap(y)])
    wrong = [y for y in years if not leap(y)]
    r = mcq("इनमें से कौन सा लीप वर्ष (Leap Year) है?", right, rng.sample(wrong, 6),
            hint="4 से पूरा भाग जाए (शताब्दी वर्ष हो तो 400 से)", diff=3, rng=rng)
    if r:
        r["uniq"] = r["q"] + "|" + ",".join(sorted(r["options"]))
    return r


def to12(h, m):
    part = "सुबह" if 4 <= h < 12 else ("दोपहर" if 12 <= h < 16 else ("शाम" if 16 <= h < 20 else "रात"))
    hh = h % 12 or 12
    return f"{part} {hh}:{m:02d}"


def g_24h(rng):
    h = rng.randint(0, 23)
    m = rng.choice([0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55])
    if rng.random() < 0.5:
        return mcq(f"24-घंटे की घड़ी में {h:02d}:{m:02d} का मतलब क्या है?", to12(h, m),
                   [to12((h + 12) % 24, m), to12((h + 1) % 24, m), to12(h, (m + 30) % 60), to12((h + 11) % 24, m)],
                   hint="12 से बड़ा हो तो 12 घटाओ", diff=3, rng=rng)
    return mcq(f"'{to12(h, m)}' को 24-घंटे की घड़ी में कैसे लिखेंगे?", f"{h:02d}:{m:02d}",
               [f"{(h + 12) % 24:02d}:{m:02d}", f"{h % 12:02d}:{m:02d}" if h > 12 else f"{h + 1:02d}:{m:02d}",
                f"{(h + 1) % 24:02d}:{m:02d}", f"{h:02d}:{(m + 15) % 60:02d}"],
               hint="दोपहर 12 बजे के बाद 12 जोड़ो", diff=3, rng=rng)


FIXED_TIME1 = [
    ("सूरज कब निकलता है?", "सुबह", ["रात", "शाम", "आधी रात"], "☀️ दिन की शुरुआत"),
    ("हम रात को क्या करते हैं?", "सोते हैं", ["स्कूल जाते हैं", "नाश्ता करते हैं", "खेत जाते हैं"], "🌙 आराम का समय"),
    ("एक सप्ताह में कितने दिन होते हैं?", "7", ["5", "6", "10", "12"], "सोमवार से रविवार"),
    ("एक दिन में कितने घंटे होते हैं?", "24", ["12", "60", "7", "30"], "दिन + रात"),
    ("एक घंटे में कितने मिनट होते हैं?", "60", ["30", "100", "24", "12"], "बड़ी सुई का पूरा चक्कर"),
    ("एक साल में कितने महीने होते हैं?", "12", ["10", "7", "24", "30"], "जनवरी से दिसंबर"),
    ("घड़ी की कौन सी सुई घंटा बताती है?", "छोटी सुई", ["बड़ी सुई", "सबसे पतली सुई", "कोई नहीं"], "छोटी = घंटा"),
    ("घड़ी की कौन सी सुई मिनट बताती है?", "बड़ी सुई", ["छोटी सुई", "कोई नहीं", "दोनों नहीं"], "बड़ी = मिनट"),
    ("रविवार के बाद कौन सा दिन आता है?", "सोमवार", ["शनिवार", "मंगलवार", "शुक्रवार"], "नया सप्ताह शुरू"),
    ("चाँद और तारे कब दिखते हैं?", "रात को", ["दोपहर को", "सुबह को", "कभी नहीं"], "🌙⭐ अंधेरे में"),
    ("हम नाश्ता कब करते हैं?", "सुबह", ["रात", "आधी रात", "शाम"], "दिन का पहला खाना"),
]


# ─────────────────────────── fractions / decimals / % ───────────────────────────
def g_frac_basic(rng):
    t = rng.randint(0, 2)
    if t == 0:
        n = rng.randrange(2, 60, 2)
        return mcq(f"{n} का आधा (1/2) कितना होता है?", n // 2, near_numbers(n // 2, rng, 3) + [n * 2],
                   hint="2 बराबर हिस्से करो", diff=1, rng=rng)
    if t == 1:
        n = rng.randrange(4, 80, 4)
        return mcq(f"{n} का एक-चौथाई (1/4) कितना होता है?", n // 4, near_numbers(n // 4, rng, 3) + [n // 2],
                   hint="4 बराबर हिस्से करो", diff=2, rng=rng)
    d = rng.randint(2, 8)
    k = rng.randint(1, d - 1)
    obj = rng.choice(["रोटी", "केक", "पिज़्ज़ा", "कागज़", "चॉकलेट", "तरबूज़"])
    w = [f"{d}/{k}", f"{k}/{d + 1}", f"{d - k}/{d}" if d - k != k else f"{k + 1}/{d}", f"1/{d * k}", f"{k}/{d + 2}"]
    return mcq(f"एक {obj} को {d} बराबर हिस्सों में बाँटा और {k} हिस्से लिए। यह कौन सी भिन्न है?",
               f"{k}/{d}", w, hint="ऊपर = लिए गए हिस्से, नीचे = कुल हिस्से", diff=2, rng=rng)


def g_frac_mid(rng):
    t = rng.randint(0, 2)
    if t == 0:
        a, b = rng.randint(1, 5), rng.randint(2, 9)
        if a >= b:
            a, b = 1, b
        m = rng.randint(2, 6)
        return mcq(f"{a}/{b} के बराबर (तुल्य) भिन्न कौन सी है?", f"{a * m}/{b * m}",
                   [f"{a * m}/{b * m + 1}", f"{a + m}/{b + m}", f"{a * m}/{b * (m + 1)}", f"{a * (m + 1)}/{b * m}"],
                   hint="ऊपर और नीचे को एक ही संख्या से गुणा करो", diff=2, rng=rng)
    if t == 1:
        d = rng.randint(5, 15)
        ks = rng.sample(range(1, d), 4)
        big = max(ks)
        r = mcq("इनमें से सबसे बड़ी भिन्न कौन सी है?", f"{big}/{d}", [f"{k}/{d}" for k in ks if k != big],
                hint="नीचे की संख्या समान हो तो ऊपर वाली बड़ी = भिन्न बड़ी", diff=2, rng=rng)
        if r:
            r["uniq"] = r["q"] + "|" + ",".join(sorted(r["options"]))
        return r
    b = rng.randint(2, 10)
    a = rng.randint(1, b - 1)
    n = b * rng.randint(2, 12)
    ans = n // b * a
    return mcq(f"{n} का {a}/{b} कितना होगा?", ans, near_numbers(ans, rng, 4) + [n // b],
               hint=f"पहले {n} ÷ {b}, फिर × {a}", diff=2, rng=rng)


def fstr(f):
    f = Fraction(f)
    if f.denominator == 1:
        return str(f.numerator)
    if f > 1:
        w = f.numerator // f.denominator
        r = f - w
        return f"{w} {r.numerator}/{r.denominator}"
    return f"{f.numerator}/{f.denominator}"


def g_frac_add(different):
    def g(rng):
        if not different:
            d = rng.randint(3, 15)
            a, b = rng.randint(1, d - 1), rng.randint(1, d - 1)
            sub = rng.random() < 0.4 and a != b
            if sub:
                a, b = max(a, b), min(a, b)
                res = Fraction(a - b, d)
                q = f"{a}/{d} - {b}/{d} = ?"
                wrong = [f"{a - b}/{2 * d}", fstr(Fraction(a + b, d)), f"{a - b + 1}/{d}", f"{a}/{d}"]
            else:
                res = Fraction(a + b, d)
                q = f"{a}/{d} + {b}/{d} = ?"
                wrong = [f"{a + b}/{2 * d}", f"{a + b + 1}/{d}", fstr(Fraction(abs(a - b) or 1, d)), f"{a * b}/{d}"]
            return mcq(q, fstr(res), wrong, hint="हर (नीचे) समान है — सिर्फ़ ऊपर जोड़ो/घटाओ, फिर सरल करो",
                       diff=2, rng=rng)
        b_, d_ = rng.randint(2, 9), rng.randint(2, 9)
        if b_ == d_:
            d_ += 1
        a_, c_ = rng.randint(1, b_), rng.randint(1, d_)
        res = Fraction(a_, b_) + Fraction(c_, d_)
        return mcq(f"{a_}/{b_} + {c_}/{d_} = ? (सरलतम रूप)", fstr(res),
                   [f"{a_ + c_}/{b_ + d_}", fstr(res + Fraction(1, b_ * d_)), fstr(res - Fraction(1, b_ * d_)),
                    f"{a_ * c_}/{b_ * d_}"], hint="पहले हर (denominator) का LCM लो", diff=3, rng=rng)
    return g


def dstr(x):
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return s if s != "-0" else "0"


def g_decimal(rng):
    t = rng.randint(0, 3)
    if t == 0:
        a, b = rng.randint(1, 999) / 10, rng.randint(1, 999) / 10
        s = round(a + b, 2)
        return mcq(f"{dstr(a)} + {dstr(b)} = ?", dstr(s), [dstr(s + 1), dstr(s - 0.1), dstr(s + 0.1), dstr(s * 10)],
                   hint="दशमलव बिंदु एक सीध में रखकर जोड़ो", diff=2, rng=rng)
    if t == 1:
        a = rng.randint(50, 999) / 10
        b = rng.randint(1, int(a * 10)) / 10
        s = round(a - b, 2)
        return mcq(f"{dstr(a)} - {dstr(b)} = ?", dstr(s), [dstr(s + 1), dstr(s - 0.1), dstr(s + 0.1), dstr(round(a + b, 2))],
                   hint="दशमलव बिंदु एक सीध में रखो", diff=2, rng=rng)
    if t == 2:
        k = rng.randint(1, 99)
        den = 10 if k < 10 else 100
        val = k / den
        return mcq(f"{k}/{den} को दशमलव में कैसे लिखेंगे?", dstr(val),
                   [dstr(val * 10), dstr(val / 10), f"{k}.{den}", dstr(val + 0.1)],
                   hint="10 से भाग = 1 अंक दशमलव के बाद, 100 = 2 अंक", diff=2, rng=rng)
    base = rng.randint(1, 9)
    c = [base / 10, base / 10 + rng.randint(1, 9) / 100, base / 100 + rng.randint(1, 9) / 1000,
         (base + rng.randint(-1, 1) or 1) / 10 + rng.randint(1, 9) / 1000]
    c = sorted(set(dstr(x) for x in c))
    if len(c) < 4:
        return None
    big = max(c, key=float)
    r = mcq("इनमें से सबसे बड़ी दशमलव संख्या कौन सी है?", big, [x for x in c if x != big],
            hint="दशमलव के बाद पहला अंक पहले मिलाओ", diff=3, rng=rng)
    if r:
        r["uniq"] = r["q"] + "|" + ",".join(sorted(r["options"]))
    return r


def g_percent(rng):
    p = rng.choice([5, 10, 20, 25, 50, 75, 40, 60])
    n = rng.randint(1, 40) * (100 // gcd(100, p))
    ans = n * p // 100
    if rng.random() < 0.7:
        return mcq(f"{n} का {p}% कितना होगा?", ans, near_numbers(ans, rng, 5) + [n - ans if n - ans != ans else ans + 5],
                   hint=f"{p}% = {p}/100", diff=2 if p in (10, 50, 25) else 3, rng=rng)
    tot = rng.choice([20, 25, 40, 50])
    got = rng.randint(1, tot)
    pc = got * 100 / tot
    if pc != int(pc):
        return None
    name = rng.choice(NAMES)
    return mcq(f"{name} को {tot} में से {got} अंक मिले। उसका प्रतिशत कितना है?", f"{int(pc)}%",
               [f"{x}%" for x in near_numbers(int(pc), rng, 10) if x <= 100] + [f"{got}%"],
               hint="(मिले अंक ÷ कुल अंक) × 100", diff=3, rng=rng)


# ─────────────────────────── factors / HCF / primes ───────────────────────────
PRIMES = [p for p in range(2, 100) if all(p % d for d in range(2, int(p ** .5) + 1))]


def g_factors(rng):
    t = rng.randint(0, 4)
    if t == 0:
        n = rng.randint(2, 12)
        right = n * rng.randint(2, 12)
        wrong = [x for x in range(n + 1, n * 13) if x % n]
        r = mcq(f"इनमें से कौन सी संख्या {n} का गुणज (multiple) है?", right, rng.sample(wrong, 6),
                hint=f"{n} के पहाड़े में ढूँढो", diff=2, rng=rng)
    elif t == 1:
        right = rng.choice(PRIMES)
        wrong = [x for x in range(4, 100) if x not in PRIMES]
        r = mcq("इनमें से कौन सी अभाज्य (Prime) संख्या है?", right, rng.sample(wrong, 6),
                hint="अभाज्य संख्या के सिर्फ़ 2 गुणनखंड: 1 और खुद", diff=2, rng=rng)
    elif t == 2:
        n = rng.randint(6, 60)
        f = [d for d in range(1, n + 1) if n % d == 0]
        right = rng.choice(f[1:-1] or f)
        wrong = [x for x in range(2, n) if n % x]
        if len(wrong) < 3:
            return None
        r = mcq(f"इनमें से कौन सा {n} का गुणनखंड (factor) है?", right, rng.sample(wrong, min(6, len(wrong))),
                hint=f"जो {n} को पूरा-पूरा भाग दे", diff=2, rng=rng)
    elif t == 3:
        g_ = rng.randint(2, 12)
        a, b = g_ * rng.randint(1, 9), g_ * rng.randint(1, 9)
        if a == b:
            return None
        h = gcd(a, b)
        return mcq(f"{a} और {b} का म.स. (HCF) क्या है?", h, [x for x in {1, 2, h * 2, a, b, h + 1, a * b // h} if x != h],
                   hint="दोनों का सबसे बड़ा साझा गुणनखंड", diff=3, rng=rng)
    else:
        a, b = rng.randint(2, 15), rng.randint(2, 15)
        if a == b:
            return None
        l_ = a * b // gcd(a, b)
        return mcq(f"{a} और {b} का ल.स. (LCM) क्या है?", l_, [x for x in {a * b, l_ * 2, a + b, gcd(a, b), l_ + a} if x != l_],
                   hint="सबसे छोटा साझा गुणज", diff=3, rng=rng)
    if r:
        r["uniq"] = r["q"] + "|" + ",".join(sorted(r["options"]))
    return r


# ─────────────────────────── geometry ───────────────────────────
def g_geometry(level):
    def g(rng):
        choices = ["per_rect", "per_sq", "area_rect", "area_sq"]
        if level >= 5:
            choices += ["vol", "angle_type", "angle_type"]
        if level >= 6:
            choices += ["comp", "supp", "tri"]
        t = rng.choice(choices)
        if t == "per_rect":
            l_, b = rng.randint(3, 40), rng.randint(2, 30)
            p = 2 * (l_ + b)
            return mcq(f"एक आयत की लंबाई {l_} सेमी और चौड़ाई {b} सेमी है। उसका परिमाप (Perimeter) कितना है?",
                       f"{p} सेमी", [f"{l_ * b} सेमी", f"{l_ + b} सेमी", f"{p + 2} सेमी", f"{p - 4} सेमी"],
                       hint="परिमाप = 2 × (लंबाई + चौड़ाई)", diff=2, rng=rng)
        if t == "per_sq":
            s = rng.randint(2, 50)
            return mcq(f"एक वर्ग की भुजा {s} सेमी है। उसका परिमाप कितना है?", f"{4 * s} सेमी",
                       [f"{s * s} सेमी", f"{2 * s} सेमी", f"{4 * s + 4} सेमी", f"{3 * s} सेमी"],
                       hint="परिमाप = 4 × भुजा", diff=2, rng=rng)
        if t == "area_rect":
            l_, b = rng.randint(3, 30), rng.randint(2, 20)
            return mcq(f"एक आयत की लंबाई {l_} मी और चौड़ाई {b} मी है। उसका क्षेत्रफल (Area) कितना है?",
                       f"{l_ * b} वर्ग मी", [f"{2 * (l_ + b)} वर्ग मी", f"{l_ + b} वर्ग मी", f"{l_ * b + l_} वर्ग मी",
                                           f"{l_ * b - b} वर्ग मी"], hint="क्षेत्रफल = लंबाई × चौड़ाई", diff=2, rng=rng)
        if t == "area_sq":
            s = rng.randint(2, 25)
            return mcq(f"एक वर्ग की भुजा {s} सेमी है। उसका क्षेत्रफल कितना है?", f"{s * s} वर्ग सेमी",
                       [f"{4 * s} वर्ग सेमी", f"{2 * s} वर्ग सेमी", f"{s * s + s} वर्ग सेमी", f"{(s + 1) ** 2} वर्ग सेमी"],
                       hint="क्षेत्रफल = भुजा × भुजा", diff=2, rng=rng)
        if t == "vol":
            l_, b, h = rng.randint(2, 12), rng.randint(2, 10), rng.randint(2, 10)
            v = l_ * b * h
            return mcq(f"एक डिब्बे (घनाभ) की लंबाई {l_}, चौड़ाई {b} और ऊँचाई {h} सेमी है। आयतन (Volume) कितना है?",
                       f"{v} घन सेमी", [f"{l_ + b + h} घन सेमी", f"{l_ * b} घन सेमी", f"{v + l_ * b} घन सेमी",
                                       f"{2 * (l_ * b + b * h + h * l_)} घन सेमी"],
                       hint="आयतन = लंबाई × चौड़ाई × ऊँचाई", diff=3, rng=rng)
        if t == "angle_type":
            a = rng.choice([rng.randint(5, 89), 90, rng.randint(91, 179), 180] + ([rng.randint(181, 359)] if level >= 6 else []))
            kind = ("न्यून कोण (Acute)" if a < 90 else "समकोण (Right)" if a == 90 else
                    "अधिक कोण (Obtuse)" if a < 180 else "ऋजु कोण (Straight)" if a == 180 else "प्रतिवर्ती कोण (Reflex)")
            allk = ["न्यून कोण (Acute)", "समकोण (Right)", "अधिक कोण (Obtuse)", "ऋजु कोण (Straight)", "प्रतिवर्ती कोण (Reflex)"]
            return mcq(f"{a}° का कोण किस प्रकार का है?", kind, allk,
                       hint="90° से कम = न्यून, 90° = समकोण, 90°–180° = अधिक", diff=2, rng=rng)
        if t == "comp":
            a = rng.randint(5, 85)
            return mcq(f"{a}° का पूरक कोण (Complement) कितना है?", f"{90 - a}°",
                       [f"{180 - a}°", f"{90 - a + 10}°", f"{a}°", f"{360 - a}°"], hint="पूरक कोणों का योग = 90°", diff=3, rng=rng)
        if t == "supp":
            a = rng.randint(5, 175)
            return mcq(f"{a}° का संपूरक कोण (Supplement) कितना है?", f"{180 - a}°",
                       [f"{abs(90 - a)}°", f"{180 - a + 10}°", f"{360 - a}°", f"{a + 90}°"], hint="संपूरक कोणों का योग = 180°",
                       diff=3, rng=rng)
        a, b = rng.randint(20, 100), rng.randint(20, 100)
        if a + b >= 170:
            return None
        c = 180 - a - b
        return mcq(f"एक त्रिभुज के दो कोण {a}° और {b}° हैं। तीसरा कोण कितना है?", f"{c}°",
                   [f"{360 - a - b}°", f"{c + 10}°", f"{abs(90 - a - b) or 45}°", f"{a + b}°"],
                   hint="त्रिभुज के तीनों कोणों का योग = 180°", diff=3, rng=rng)
    return g


# ─────────────────────────── class 6 algebra / integers ───────────────────────────
def g_integers(rng):
    t = rng.randint(0, 2)
    a, b = rng.randint(-30, 30), rng.randint(-30, 30)
    if t == 0:
        s = a + b
        return mcq(f"({a}) + ({b}) = ?", s, near_numbers(s, rng, 5, True) + [a - b, -s],
                   hint="एक जैसे चिह्न: जोड़ो; अलग चिह्न: घटाओ, बड़े का चिह्न लो", diff=3, rng=rng)
    if t == 1:
        s = a - b
        return mcq(f"({a}) - ({b}) = ?", s, near_numbers(s, rng, 5, True) + [a + b, -s],
                   hint="घटाना = उल्टे चिह्न वाली संख्या जोड़ना", diff=3, rng=rng)
    nums = rng.sample(range(-50, 30), 4)
    ans = min(nums)
    r = mcq("इनमें से सबसे छोटी संख्या कौन सी है?", ans, [x for x in nums if x != ans],
            hint="संख्या रेखा पर सबसे बाईं ओर वाली", diff=2, rng=rng)
    if r:
        r["uniq"] = r["q"] + "|" + ",".join(sorted(r["options"]))
    return r


def g_algebra(rng):
    t = rng.randint(0, 3)
    x = rng.randint(1, 30)
    a = rng.randint(1, 30)
    if t == 0:
        return mcq(f"यदि x + {a} = {x + a}, तो x = ?", x, near_numbers(x, rng, 4) + [x + 2 * a],
                   hint=f"दोनों ओर से {a} घटाओ", diff=2, rng=rng)
    if t == 1:
        return mcq(f"यदि x - {a} = {x}, तो x = ?", x + a, near_numbers(x + a, rng, 4) + [x - a if x > a else x + 2 * a],
                   hint=f"दोनों ओर {a} जोड़ो", diff=2, rng=rng)
    if t == 2:
        k = rng.randint(2, 12)
        return mcq(f"यदि {k}x = {k * x}, तो x = ?", x, near_numbers(x, rng, 3) + [k * x - k],
                   hint=f"दोनों ओर {k} से भाग दो", diff=3, rng=rng)
    k, c = rng.randint(2, 9), rng.randint(1, 20)
    v = rng.randint(1, 12)
    return mcq(f"यदि x = {v}, तो {k}x + {c} का मान क्या है?", k * v + c,
               near_numbers(k * v + c, rng, 5) + [k + v + c, k * (v + c)], hint=f"x की जगह {v} रखो", diff=3, rng=rng)


def g_ratio(rng):
    if rng.random() < 0.5:
        x, y = rng.randint(1, 12), rng.randint(1, 12)
        if gcd(x, y) != 1 or x == y:
            return None
        k = rng.randint(2, 12)
        return mcq(f"{x * k} : {y * k} का सरलतम रूप क्या है?", f"{x} : {y}",
                   [f"{y} : {x}", f"{x * 2} : {y}", f"{x} : {y + 1}", f"{x + 1} : {y}"],
                   hint="दोनों को उनके HCF से भाग दो", diff=3, rng=rng)
    return g_money_cost(rng)


def g_bodmas(rng):
    a, b, c = rng.randint(2, 20), rng.randint(2, 12), rng.randint(2, 12)
    t = rng.randint(0, 3)
    if t == 0:
        ans, wrong = a + b * c, (a + b) * c
        q = f"{a} + {b} × {c} = ?"
    elif t == 1:
        ans, wrong = a * (b + c), a * b + c
        q = f"{a} × ({b} + {c}) = ?"
    elif t == 2:
        n = b * c
        ans, wrong = a * 10 - n // c, (a * 10 - n) // c
        q = f"{a * 10} - {n} ÷ {c} = ?"
    else:
        n = c * rng.randint(2, 10)
        ans, wrong = n // c * b, n // (c * b) if c * b else 0
        q = f"{n} ÷ {c} × {b} = ?"
    return mcq(q, ans, [wrong] + near_numbers(ans, rng, 5), hint="BODMAS: कोष्ठक → भाग → गुणा → जोड़ → घटाना",
               diff=3, rng=rng)


def g_speed(rng):
    s, t = rng.randint(10, 90), rng.randint(2, 8)
    k = rng.randint(0, 2)
    if k == 0:
        return mcq(f"एक बस {s} किमी/घंटा की चाल से {t} घंटे चलती है। कितनी दूरी तय करेगी?", f"{s * t} किमी",
                   [f"{s + t} किमी", f"{s * t + s} किमी", f"{s * (t - 1)} किमी", f"{s * t * 2} किमी"],
                   hint="दूरी = चाल × समय", diff=3, rng=rng)
    if k == 1:
        return mcq(f"एक साइकिल {t} घंटे में {s * t} किमी चलती है। उसकी चाल कितनी है?", f"{s} किमी/घंटा",
                   [f"{s * t} किमी/घंटा", f"{s + t} किमी/घंटा", f"{s + 5} किमी/घंटा", f"{max(1, s - 5)} किमी/घंटा"],
                   hint="चाल = दूरी ÷ समय", diff=3, rng=rng)
    cp = rng.randint(20, 500)
    pr = rng.randint(-cp // 3, cp // 2)
    if pr == 0:
        pr = 7
    sp = cp + pr
    name = rng.choice(NAMES)
    word = "लाभ (Profit)" if pr > 0 else "हानि (Loss)"
    return mcq(f"{name} ने एक खिलौना ₹{cp} में खरीदा और ₹{sp} में बेचा। कितना {word} हुआ?", f"₹{abs(pr)}",
               [f"₹{cp + sp}", f"₹{abs(pr) + 10}", f"₹{abs(pr) * 2}", f"₹{max(1, abs(pr) - 5)}"],
               hint="लाभ = बेचने का मूल्य − ख़रीद मूल्य", diff=3, rng=rng)


def g_pattern(rng):
    start, step = rng.randint(1, 50), rng.randint(2, 10)
    seq = [start + i * step for i in range(5)]
    return mcq(f"पैटर्न पूरा करो: {', '.join(map(str, seq[:4]))}, ?", seq[4],
               near_numbers(seq[4], rng, step) + [seq[4] + step], hint=f"हर बार कितना बढ़ रहा है?", diff=2, rng=rng)


# ─────────────────────────── chapters ───────────────────────────
def C(cls, key, title, level, content, visual, gen):
    return chapter(cls, S, key, title, level, content, visual, gen)


CHAPTERS = [
    # Class 1
    C(1, "c1_count", "गिनती (Counting)", 1, "चीज़ों को एक-एक करके गिनना सीखो।\nउंगली रखो और बोलो: एक, दो, तीन…", "🍎🍎🍎 = 3", g_count(20)),
    C(1, "c1_numbers", "संख्याएँ 1–100", 1, "हर संख्या के बाद अगली संख्या एक ज़्यादा होती है।\nपहले वाली संख्या एक कम होती है।", "4 → 5 → 6",
      mix((g_after_before(1, 100), 3), (g_compare(1, 99), 2), (g_num_name(50), 2))),
    C(1, "c1_add", "जोड़ (20 तक)", 1, "जब हम चीज़ें मिलाते हैं तो जोड़ते हैं।\n3 + 2 = 5", "🍎🍎🍎 + 🍎🍎 = 5", g_add(0, 10)),
    C(1, "c1_sub", "घटाना (20 तक)", 2, "जब चीज़ें कम होती हैं तो घटाते हैं।\n5 − 2 = 3", "🎈🎈🎈🎈🎈 − 🎈🎈 = 3", g_sub(1, 20)),
    C(1, "c1_shapes", "आकार (Shapes)", 2, "हमारे आस-पास हर चीज़ का कोई आकार है — गोल, त्रिभुज, वर्ग, आयत।", "⚪ 🔺 🟥 ▭",
      g_fixed(FIXED_SHAPES[:10])),
    C(1, "c1_time", "समय (Time) ⏰", 2, "सुबह सूरज निकलता है, रात को चाँद।\nघड़ी की छोटी सुई घंटा बताती है।", "🌅 सुबह · 🌙 रात · 🕐",
      mix((g_fixed(FIXED_TIME1), 3), (g_clock_hour, 2), (g_day_after(2), 1))),
    C(1, "c1_money", "पैसे (Money)", 3, "₹1, ₹2, ₹5, ₹10 के सिक्के होते हैं।\nसिक्के जोड़कर कुल पैसे बताओ।", "🪙 ₹1 ₹2 ₹5 ₹10",
      g_money_sum([1, 2, 5, 10])),
    # Class 2
    C(2, "c2_numbers", "संख्याएँ 1000 तक", 1, "हर संख्या में इकाई, दहाई, सैकड़ा होते हैं।\n347 = 300 + 40 + 7", "347 → 3 सैकड़ा 4 दहाई 7 इकाई",
      mix((g_place_value(3), 3), (g_compare(10, 999), 2), (g_after_before(10, 999), 2), (g_num_name(100), 2), (g_even_odd(100), 1))),
    C(2, "c2_add", "जोड़ (2 अंक)", 1, "इकाई से इकाई और दहाई से दहाई जोड़ो।\n10 से ज़्यादा हो तो हासिल ले जाओ।", "27 + 15 = 42", g_add(10, 99)),
    C(2, "c2_sub", "घटाना (2 अंक)", 2, "इकाई छोटी हो तो दहाई से उधार लो।", "42 − 17 = 25", g_sub(10, 99)),
    C(2, "c2_mul", "गुणा (पहाड़े 2–5)", 2, "गुणा = बार-बार जोड़ना।\n3 × 4 = 4 + 4 + 4 = 12", "🍬🍬🍬🍬 ×3 = 12", g_mul(2, 5, 1, 10)),
    C(2, "c2_time", "समय और घड़ी ⏰", 2, "बड़ी सुई 12 पर = पूरे घंटे।\nबड़ी सुई 6 पर = साढ़े (30 मिनट)।", "🕒 3:00 · 🕞 3:30",
      mix((g_clock_hour, 2), (g_clock_half, 2), (g_day_after(3), 1), (g_month, 1), (g_fixed(FIXED_TIME1), 1))),
    C(2, "c2_money", "पैसे और हिसाब", 3, "सामान ख़रीदने पर बचे पैसे = दिए पैसे − कीमत", "₹50 − ₹35 = ₹15",
      mix((g_money_sum([1, 2, 5, 10, 20, 50]), 1), (g_money_change(99, [10, 20, 50, 100]), 1))),
    C(2, "c2_measure", "मापन (Measurement)", 3, "लंबाई: मीटर, सेंटीमीटर\nवज़न: किलोग्राम, ग्राम\nद्रव: लीटर", "📏 ⚖️ 🥛",
      mix((g_measure, 3), (g_fixed(FIXED_SHAPES), 1))),
    # Class 3
    C(3, "c3_numbers", "संख्याएँ (4 अंक तक)", 1, "हज़ार, सैकड़ा, दहाई, इकाई — हर स्थान का अपना मान।", "4,582",
      mix((g_place_value(4), 3), (g_compare(100, 9999), 2), (g_even_odd(1000), 1), (g_rounding(3, 10), 1))),
    C(3, "c3_add", "जोड़ (3 अंक)", 1, "इकाई, दहाई, सैकड़ा क्रम से जोड़ो। हासिल मत भूलो।", "256 + 178 = 434", g_add(100, 999)),
    C(3, "c3_sub", "घटाना (3 अंक)", 2, "ज़रूरत हो तो उधार लो।", "503 − 278 = 225", g_sub(100, 999)),
    C(3, "c3_mul", "गुणा (पहाड़े 2–10)", 2, "पहाड़े याद करो — गुणा आसान हो जाएगा।", "7 × 8 = 56",
      mix((g_mul(2, 10, 1, 10), 3), (g_mul(11, 99, 2, 9), 1))),
    C(3, "c3_div", "भाग (Division)", 3, "भाग = बराबर बाँटना।\n12 ÷ 3 = 4", "🍪🍪🍪🍪🍪🍪 ÷ 2 = 3", g_div(1, 10, 2, 10)),
    C(3, "c3_frac", "भिन्न (आधा, चौथाई)", 3, "किसी चीज़ के बराबर हिस्से = भिन्न।\n1/2 = आधा, 1/4 = चौथाई", "🍕 ½ ¼", g_frac_basic),
    C(3, "c3_time", "समय — घंटा, मिनट ⏰", 2, "बड़ी सुई का हर अंक = 5 मिनट।\n1 घंटा = 60 मिनट", "🕓 4:15",
      mix((g_clock_minutes, 3), (g_time_convert(3), 2), (g_day_after(10), 1), (g_month, 1))),
    C(3, "c3_money", "पैसे — ख़रीदारी", 3, "कुल कीमत जोड़ो, बचे पैसे घटाकर निकालो।", "₹100 − ₹64 = ₹36",
      mix((g_money_change(499, [100, 200, 500]), 2), (g_money_cost, 1))),
    C(3, "c3_pattern", "पैटर्न (Patterns)", 3, "संख्याएँ किसी नियम से बढ़ती हैं — नियम पहचानो।", "2, 4, 6, 8, ?",
      mix((g_pattern, 1),)),
    # Class 4
    C(4, "c4_numbers", "बड़ी संख्याएँ", 1, "दस हज़ार तक की संख्याएँ, स्थानीय मान और निकटतम round करना।", "45,678",
      mix((g_place_value(5), 3), (g_rounding(4, 100), 1), (g_rounding(3, 10), 1), (g_compare(1000, 99999), 1))),
    C(4, "c4_addsub", "जोड़-घटाना (4 अंक)", 1, "बड़ी संख्याओं को स्थान के अनुसार लिखकर जोड़ो/घटाओ।", "4,352 + 2,789",
      mix((g_add(1000, 9999, True), 1), (g_sub(1000, 9999), 1))),
    C(4, "c4_mul", "गुणा (2 अंक × 2 अंक)", 2, "बड़ी संख्या का गुणा भागों में करो।", "24 × 13 = 312",
      mix((g_mul(11, 99, 11, 30), 2), (g_mul(100, 999, 2, 9), 1))),
    C(4, "c4_div", "भाग और शेषफल", 2, "भाज्य = भाजक × भागफल + शेषफल", "29 ÷ 4 = 7, शेष 1",
      mix((g_div(2, 50, 2, 12), 2), (g_remainder, 2))),
    C(4, "c4_frac", "भिन्न — तुल्य और तुलना", 3, "1/2 = 2/4 = 3/6 — ये तुल्य भिन्न हैं।", "½ = 2/4", g_frac_mid),
    C(4, "c4_geo", "परिमाप और क्षेत्रफल", 3, "परिमाप = चारों ओर की लंबाई\nक्षेत्रफल = अंदर की जगह", "▭ 2×(l+b)", g_geometry(4)),
    C(4, "c4_time", "समय और कैलेंडर ⏰📅", 2, "1 दिन = 24 घंटे, 1 सप्ताह = 7 दिन, 1 साल = 12 महीने", "📅 🕰️",
      mix((g_time_convert(4), 2), (g_duration, 2), (g_month, 1), (g_day_after(30), 1), (g_leap, 1))),
    C(4, "c4_money", "पैसे — ऐकिक नियम", 3, "पहले एक चीज़ की कीमत निकालो, फिर कई की।", "5 पेन = ₹50 → 1 पेन = ₹10",
      mix((g_money_cost, 2), (g_money_change(999, [500, 1000]), 1))),
    # Class 5
    C(5, "c5_numbers", "लाख तक की संख्याएँ", 1, "भारतीय पद्धति: इकाई, दहाई, सैकड़ा, हज़ार, दस हज़ार, लाख", "4,56,789",
      mix((g_place_value(6), 3), (g_rounding(5, 1000), 1), (g_compare(10000, 999999), 1))),
    C(5, "c5_ops", "गुणा-भाग (बड़ी संख्याएँ)", 2, "3 अंक × 2 अंक और लंबा भाग।", "245 × 12",
      mix((g_mul(100, 999, 11, 99, False), 2), (g_div(10, 200, 5, 25), 2), (g_remainder, 1))),
    C(5, "c5_factors", "गुणज, गुणनखंड, HCF-LCM", 3, "गुणनखंड = जो पूरा भाग दे\nगुणज = पहाड़े की संख्याएँ", "12 = 1,2,3,4,6,12", g_factors),
    C(5, "c5_frac", "भिन्न — जोड़ और घटाना", 3, "समान हर हो तो सिर्फ़ ऊपर जोड़ो।", "2/7 + 3/7 = 5/7",
      mix((g_frac_add(False), 2), (g_frac_mid, 1))),
    C(5, "c5_decimal", "दशमलव (Decimals)", 3, "1/10 = 0.1, 1/100 = 0.01", "0.5 = ½", g_decimal),
    C(5, "c5_geo", "क्षेत्रफल, आयतन और कोण", 3, "आयतन = l × b × h\n90° = समकोण", "📦 📐", g_geometry(5)),
    C(5, "c5_percent", "प्रतिशत (Percentage)", 3, "प्रतिशत = सौ में से कितना।\n50% = आधा", "25% = ¼", g_percent),
    C(5, "c5_time", "समय — 24 घंटे की घड़ी ⏰", 2, "दोपहर 1 बजे = 13:00\nरात 9 बजे = 21:00", "🕐 13:00",
      mix((g_24h, 2), (g_duration, 2), (g_time_convert(5), 1), (g_leap, 1))),
    # Class 6
    C(6, "c6_integers", "पूर्णांक (Integers)", 2, "शून्य से छोटी संख्याएँ ऋणात्मक होती हैं: −1, −2, −3…", "−3 ← 0 → +3", g_integers),
    C(6, "c6_hcf", "HCF, LCM और अभाज्य संख्याएँ", 2, "HCF = सबसे बड़ा साझा गुणनखंड\nLCM = सबसे छोटा साझा गुणज", "HCF(12,18)=6", g_factors),
    C(6, "c6_frac", "भिन्न और दशमलव", 3, "अलग-अलग हर वाली भिन्नें जोड़ने के लिए LCM लो।", "1/2 + 1/3 = 5/6",
      mix((g_frac_add(True), 2), (g_decimal, 2), (g_frac_add(False), 1))),
    C(6, "c6_ratio", "अनुपात और ऐकिक नियम", 3, "अनुपात = दो राशियों की तुलना\n10 : 15 = 2 : 3", "⚖️ 2 : 3", g_ratio),
    C(6, "c6_algebra", "बीजगणित (Algebra)", 3, "x एक अज्ञात संख्या है। समीकरण हल करके x निकालो।", "x + 5 = 12 → x = 7", g_algebra),
    C(6, "c6_geo", "ज्यामिति — कोण और क्षेत्रफल", 3, "पूरक कोण = 90°, संपूरक = 180°, त्रिभुज = 180°", "📐", g_geometry(6)),
    C(6, "c6_bodmas", "सरलीकरण (BODMAS)", 3, "क्रम: कोष्ठक → भाग → गुणा → जोड़ → घटाना", "2 + 3 × 4 = 14", g_bodmas),
    C(6, "c6_percent", "प्रतिशत, लाभ-हानि", 3, "लाभ = बेचने का मूल्य − ख़रीद मूल्य", "💰 %", mix((g_percent, 1), (g_speed, 1))),
    C(6, "c6_time", "समय, चाल और दूरी ⏰", 3, "दूरी = चाल × समय", "🚌 60 किमी/घंटा",
      mix((g_speed, 2), (g_24h, 1), (g_duration, 1), (g_leap, 1))),
]
