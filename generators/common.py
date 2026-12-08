"""
Common helpers for VidyaVoice question generators.

Every generator returns a question dict made by mcq():
    {q, options[4], answer(int), hint, spoken_q, difficulty, uniq}
`uniq` is the text used for de-duplication inside a chapter.
"""
import random

NAMES = ["रवि", "सीता", "अमन", "प्रिया", "राहुल", "नेहा", "अर्जुन", "मीना", "कबीर", "पूजा",
         "मोहन", "गीता", "इमरान", "फ़ातिमा", "हरप्रीत", "जॉन", "लक्ष्मी", "सुरेश", "अनीता", "विक्रम",
         "आयशा", "दीपक", "काव्या", "रोहन", "सुनीता", "फ़रहान", "तारा", "गोविंद", "राधा", "सलीम",
         "जसलीन", "बबलू", "चिंटू", "मुन्नी", "रीना", "सोनू", "पिंकी", "राजू", "शबनम", "धर्मेंद्र"]

# (plural noun, emoji)
ITEMS = [("सेब", "🍎"), ("आम", "🥭"), ("केले", "🍌"), ("पेंसिल", "✏️"), ("किताबें", "📚"),
         ("गुब्बारे", "🎈"), ("कंचे", "🔵"), ("टॉफ़ियाँ", "🍬"), ("फूल", "🌸"), ("अंडे", "🥚"),
         ("चूड़ियाँ", "⭕"), ("कॉपियाँ", "📒"), ("बिस्कुट", "🍪"), ("पतंगें", "🪁"), ("गेंदें", "⚽"),
         ("संतरे", "🍊"), ("लड्डू", "🟡"), ("दीये", "🪔"), ("तारे", "⭐"), ("मछलियाँ", "🐟")]

EMOJI_COUNT = ["🍎", "🍌", "⭐", "🌸", "🐟", "🎈", "🍬", "⚽", "🐥", "🍊", "🌳", "🚗", "🦋", "🍪", "🪁"]

HINDI_NUM = ["शून्य", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ", "दस",
             "ग्यारह", "बारह", "तेरह", "चौदह", "पंद्रह", "सोलह", "सत्रह", "अठारह", "उन्नीस", "बीस",
             "इक्कीस", "बाईस", "तेईस", "चौबीस", "पच्चीस", "छब्बीस", "सत्ताईस", "अट्ठाईस", "उनतीस", "तीस",
             "इकतीस", "बत्तीस", "तैंतीस", "चौंतीस", "पैंतीस", "छत्तीस", "सैंतीस", "अड़तीस", "उनतालीस", "चालीस",
             "इकतालीस", "बयालीस", "तैंतालीस", "चवालीस", "पैंतालीस", "छियालीस", "सैंतालीस", "अड़तालीस", "उनचास", "पचास",
             "इक्यावन", "बावन", "तिरपन", "चौवन", "पचपन", "छप्पन", "सत्तावन", "अट्ठावन", "उनसठ", "साठ",
             "इकसठ", "बासठ", "तिरसठ", "चौंसठ", "पैंसठ", "छियासठ", "सड़सठ", "अड़सठ", "उनहत्तर", "सत्तर",
             "इकहत्तर", "बहत्तर", "तिहत्तर", "चौहत्तर", "पचहत्तर", "छिहत्तर", "सतहत्तर", "अठहत्तर", "उनासी", "अस्सी",
             "इक्यासी", "बयासी", "तिरासी", "चौरासी", "पचासी", "छियासी", "सत्तासी", "अट्ठासी", "नवासी", "नब्बे",
             "इक्यानवे", "बानवे", "तिरानवे", "चौरानवे", "पचानवे", "छियानवे", "सत्तानवे", "अट्ठानवे", "निन्यानवे", "सौ"]

EN_NUM = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
          "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen",
          "nineteen", "twenty"]
EN_TENS = {20: "twenty", 30: "thirty", 40: "forty", 50: "fifty", 60: "sixty", 70: "seventy",
           80: "eighty", 90: "ninety"}

DAYS_HI = ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"]
MONTHS_HI = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त",
             "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]
MONTH_DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
DAYS_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August",
             "September", "October", "November", "December"]


def en_number(n):
    if n < 21:
        return EN_NUM[n]
    if n < 100:
        t, u = (n // 10) * 10, n % 10
        return EN_TENS[t] + ("" if u == 0 else "-" + EN_NUM[u])
    if n == 100:
        return "one hundred"
    return str(n)


def mcq(q, correct, distractors, hint="", spoken=None, diff=1, uniq=None, rng=None):
    """Build a 4-option MCQ. Returns None if not enough distinct distractors."""
    rng = rng or random
    c = str(correct)
    seen = {c}
    ds = []
    pool = list(distractors)
    rng.shuffle(pool)
    for d in pool:
        d = str(d)
        if d not in seen and d.strip() != "":
            seen.add(d)
            ds.append(d)
        if len(ds) == 3:
            break
    if len(ds) < 3:
        return None
    opts = ds + [c]
    rng.shuffle(opts)
    return {
        "q": q,
        "options": opts,
        "answer": opts.index(c),
        "hint": hint or "ध्यान से सोचो 🤔",
        "spoken_q": spoken or q,
        "difficulty": max(1, min(3, int(diff))),
        "uniq": uniq if uniq is not None else q,
    }


def near_numbers(n, rng, spread=None, allow_negative=False, count=8):
    """Plausible wrong numeric answers close to n."""
    spread = spread or max(3, abs(n) // 10 + 2)
    cands = {n + 1, n - 1, n + 2, n - 2, n + 10, n - 10, n + spread, n - spread}
    s = str(abs(n))
    if len(s) >= 2:
        swapped = int(s[::-1])
        cands.add(swapped if n >= 0 else -swapped)
    while len(cands) < count + 2:
        cands.add(n + rng.randint(-spread * 2, spread * 2))
    out = [c for c in cands if c != n and (allow_negative or c >= 0)]
    rng.shuffle(out)
    return out


def pick_other(values, exclude, rng, k=6):
    pool = [v for v in values if v != exclude]
    rng.shuffle(pool)
    return pool[:k]


def fact_forward(rng, bank, tmpl, hint_tmpl=None, diff=1, spoken_tmpl=None):
    """bank: list of (key, value). Asks tmpl.format(k=key) -> value."""
    k, v = rng.choice(bank)
    others = [b for a, b in bank if b != v]
    q = tmpl.format(k=k)
    h = hint_tmpl.format(k=k, v=v) if hint_tmpl else ""
    sp = spoken_tmpl.format(k=k) if spoken_tmpl else None
    return mcq(q, v, others, hint=h, diff=diff, spoken=sp, rng=rng)


def fact_reverse(rng, bank, tmpl, hint_tmpl=None, diff=1):
    """Asks tmpl.format(v=value) -> key. Skips values shared by several keys."""
    k, v = rng.choice(bank)
    if sum(1 for _, b in bank if b == v) > 1:
        return None
    others = [a for a, b in bank if b != v]
    q = tmpl.format(v=v)
    h = hint_tmpl.format(k=k, v=v) if hint_tmpl else ""
    return mcq(q, k, others, hint=h, diff=diff, rng=rng)


def which_is(rng, groups, target, tmpl, hint="", diff=1):
    """groups: dict category -> list of words. Picks 1 word from `target`
    and 3 from other categories. Uniqueness includes the option set."""
    right = rng.choice(groups[target])
    wrong_pool = [w for c, ws in groups.items() if c != target for w in ws
                  if w not in groups[target]]
    r = mcq(tmpl, right, wrong_pool, hint=hint, diff=diff, rng=rng)
    if r:
        r["uniq"] = tmpl + "|" + "|".join(sorted(r["options"]))
    return r


def chapter(cls, subj, key, title, level, content, visual, gen, cap=None):
    return {"class": cls, "subject": subj, "key": key, "title": title, "level": level,
            "content": content, "visual": visual, "gen": gen, "cap": cap}
