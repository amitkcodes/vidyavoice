"""तर्कशक्ति (Reasoning) — Class 1–6. Series, odd-one-out, analogy, coding, directions, ranking, relations."""
import string
from .common import mcq, near_numbers, NAMES, DAYS_HI, chapter, which_is

S = "tark"
AL = string.ascii_uppercase


def mix(*weighted):
    gens = [g for g, _ in weighted]
    ws = [w for _, w in weighted]
    return lambda rng: rng.choices(gens, weights=ws, k=1)[0](rng)


# ── categories for odd-one-out ──
CATS = {
    "फल": ["सेब", "आम", "केला", "अंगूर", "संतरा", "पपीता", "अमरूद", "अनार", "लीची", "चीकू", "तरबूज़", "नाशपाती"],
    "सब्ज़ी": ["आलू", "प्याज़", "टमाटर", "गाजर", "भिंडी", "बैंगन", "गोभी", "मटर", "लौकी", "पालक", "मूली", "कद्दू"],
    "जानवर": ["शेर", "हाथी", "गाय", "बकरी", "घोड़ा", "भालू", "हिरन", "बंदर", "ऊँट", "ज़ेबरा", "भैंस", "खरगोश"],
    "पक्षी": ["तोता", "मोर", "कौआ", "कबूतर", "चिड़िया", "बाज़", "उल्लू", "मैना", "बगुला", "कोयल"],
    "वाहन": ["बस", "ट्रक", "कार", "साइकिल", "रेलगाड़ी", "ऑटो", "स्कूटर", "ट्रैक्टर", "नाव", "हवाई जहाज़"],
    "रंग": ["लाल", "नीला", "हरा", "पीला", "काला", "सफ़ेद", "गुलाबी", "बैंगनी", "नारंगी", "भूरा"],
    "शरीर के अंग": ["आँख", "नाक", "कान", "हाथ", "पैर", "मुँह", "दाँत", "उंगली", "घुटना", "कंधा"],
    "पढ़ाई का सामान": ["किताब", "कॉपी", "पेंसिल", "रबर", "स्केल", "पेन", "बस्ता", "शार्पनर", "स्लेट", "चॉक"],
    "वाद्य यंत्र": ["ढोलक", "तबला", "बाँसुरी", "सितार", "हारमोनियम", "वीणा", "शहनाई", "गिटार"],
    "महीने": ["जनवरी", "मार्च", "मई", "जुलाई", "अगस्त", "अक्टूबर", "दिसंबर", "अप्रैल"],
}
CATS_EN = {
    "fruit": ["apple", "mango", "banana", "grapes", "orange", "papaya", "guava", "cherry", "pear", "plum"],
    "animal": ["lion", "tiger", "elephant", "horse", "cow", "goat", "zebra", "monkey", "bear", "deer"],
    "colour": ["red", "blue", "green", "yellow", "black", "white", "pink", "purple", "brown", "grey"],
    "vehicle": ["bus", "car", "truck", "cycle", "train", "ship", "boat", "scooter", "van", "jeep"],
    "furniture": ["chair", "table", "bed", "sofa", "stool", "desk", "cupboard", "bench"],
    "flower": ["rose", "lotus", "lily", "jasmine", "tulip", "daisy", "marigold", "sunflower"],
}


def g_odd_one(rng, en=False):
    cats = CATS_EN if en else CATS
    c_same, c_odd = rng.sample(list(cats), 2)
    same = rng.sample(cats[c_same], 3)
    odd = rng.choice(cats[c_odd])
    q = "Which one is the odd one out?" if en else "इनमें से कौन अलग (बेमेल) है?"
    r = mcq(q, odd, same, hint=(f"3 words are {c_same}" if en else f"तीन शब्द '{c_same}' हैं"), diff=1, rng=rng)
    # mcq picks 3 distractors from `same` (exactly 3) — ok
    if r:
        r["uniq"] = q + "|" + "|".join(sorted(r["options"]))
    return r


def g_odd_number(rng):
    t = rng.randint(0, 2)
    if t == 0:
        ev = [x for x in range(2, 100, 2)]
        od = [x for x in range(1, 100, 2)]
        base, odd_pool, word = (ev, od, "सम") if rng.random() < .5 else (od, ev, "विषम")
        same = rng.sample(base, 3)
        oddn = rng.choice(odd_pool)
        hint = f"तीन संख्याएँ {word} हैं"
    elif t == 1:
        k = rng.randint(3, 9)
        same = rng.sample([k * i for i in range(2, 13)], 3)
        oddn = rng.choice([x for x in range(10, 100) if x % k])
        hint = f"तीन संख्याएँ {k} के पहाड़े में हैं"
    else:
        sq = [i * i for i in range(2, 13)]
        same = rng.sample(sq, 3)
        oddn = rng.choice([x for x in range(5, 140) if x not in sq])
        hint = "तीन संख्याएँ वर्ग संख्याएँ हैं (2×2, 3×3…)"
    r = mcq("इनमें से कौन सी संख्या अलग है?", oddn, same, hint=hint, diff=2, rng=rng)
    if r:
        r["uniq"] = r["q"] + "|" + "|".join(sorted(r["options"]))
    return r


# ── series ──
def g_num_series(level):
    def g(rng):
        kinds = ["add"]
        if level >= 2:
            kinds += ["sub"]
        if level >= 3:
            kinds += ["mul", "inc"]
        if level >= 4:
            kinds += ["sq", "alt"]
        if level >= 5:
            kinds += ["cube", "fib", "mix2"]
        k = rng.choice(kinds)
        a = rng.randint(1, 10 * level)
        if k == "add":
            d = rng.randint(1, 3 + 2 * level)
            s = [a + i * d for i in range(5)]
            h = f"हर बार +{d}"
        elif k == "sub":
            d = rng.randint(2, 3 + 2 * level)
            a += d * 5
            s = [a - i * d for i in range(5)]
            h = f"हर बार −{d}"
        elif k == "mul":
            m = rng.choice([2, 3]) if level < 5 else rng.choice([2, 3, 4])
            a = rng.randint(1, 5)
            s = [a * m ** i for i in range(5)]
            h = f"हर बार ×{m}"
        elif k == "inc":
            d = rng.randint(1, 3)
            s = [a]
            for i in range(4):
                s.append(s[-1] + d + i)
            h = "अंतर हर बार 1 बढ़ रहा है"
        elif k == "sq":
            b = rng.randint(1, 8)
            s = [(b + i) ** 2 for i in range(5)]
            h = "वर्ग संख्याएँ: n × n"
        elif k == "alt":
            d1, d2 = rng.randint(2, 6), rng.randint(1, 4)
            s = [a]
            for i in range(4):
                s.append(s[-1] + (d1 if i % 2 == 0 else -d2))
            h = f"बारी-बारी +{d1} और −{d2}"
        elif k == "cube":
            b = rng.randint(1, 5)
            s = [(b + i) ** 3 for i in range(5)]
            h = "घन संख्याएँ: n × n × n"
        elif k == "fib":
            x, y = rng.randint(1, 5), rng.randint(1, 5)
            s = [x, y]
            while len(s) < 5:
                s.append(s[-1] + s[-2])
            h = "पिछली दो संख्याओं का योग"
        else:
            m, d = rng.randint(2, 3), rng.randint(1, 3)
            a = rng.randint(1, 4)
            s = [a]
            for _ in range(4):
                s.append(s[-1] * m + d)
            h = f"×{m} फिर +{d}"
        ans = s[4]
        return mcq(f"श्रृंखला पूरी करो: {', '.join(map(str, s[:4]))}, ?", ans,
                   near_numbers(ans, rng, max(2, abs(s[4] - s[3]))), hint=h,
                   diff=1 if k in ("add", "sub") else (2 if k in ("mul", "inc", "sq", "alt") else 3), rng=rng)
    return g


def g_letter_series(level):
    def g(rng):
        step = rng.randint(1, 2 + level // 2)
        n = 4
        start = rng.randint(0, 25 - step * n)
        if level >= 5 and rng.random() < 0.4:
            # paired letters like AB, CD, EF
            step = min(step, 2)
            start = rng.randint(0, 24 - (2 * step) * n)
            seq = [AL[start + i * 2 * step] + AL[start + i * 2 * step + 1] for i in range(n + 1)]
        else:
            seq = [AL[start + i * step] for i in range(n + 1)]
        ans = seq[-1]
        pool = []
        for d in (-2, -1, 1, 2, 3):
            try:
                if len(ans) == 1:
                    if AL.index(ans) + d < 0:
                        continue
                    pool.append(AL[AL.index(ans) + d])
                else:
                    i = AL.index(ans[0]) + d
                    if i < 0:
                        continue
                    pool.append(AL[i] + AL[i + 1])
            except (IndexError, ValueError):
                pass
        return mcq(f"अक्षर श्रृंखला पूरी करो: {', '.join(seq[:-1])}, ?", ans, pool,
                   hint=f"हर बार {step} अक्षर आगे", diff=2 if step > 1 else 1, rng=rng)
    return g


EMO_PAIRS = [("🔴", "🔵"), ("⭐", "🌙"), ("🍎", "🍌"), ("🟩", "🟨"), ("🐶", "🐱"), ("⚽", "🏀"),
             ("🌸", "🍃"), ("🔺", "⬛"), ("🚗", "🚲"), ("☀️", "☁️")]


def g_emoji_pattern(rng):
    a, b = rng.choice(EMO_PAIRS)
    k = rng.randint(0, 2)
    if k == 0:
        seq = [a, b] * 3
    elif k == 1:
        seq = [a, a, b] * 2
    else:
        seq = [a, b, b] * 2
    n = rng.randint(4, 5)
    ans = seq[n]
    other = b if ans == a else a
    q = "पैटर्न देखो, आगे क्या आएगा?\n" + " ".join(seq[:n]) + " ❓"
    c, d = rng.sample([p for p in EMO_PAIRS if p != (a, b)], 1)[0]
    return mcq(q, ans, [other, c, d, other + other], hint="पैटर्न का दोहराव देखो", spoken="Pattern dekho, aage kya aayega?",
               diff=1, rng=rng)


# ── analogy ──
# each group = one relation, so an analogy always uses the SAME relation on both sides
ANALOGY_GROUPS = [
    [("गाय", "दूध"), ("मधुमक्खी", "शहद"), ("मुर्गी", "अंडा"), ("भेड़", "ऊन"), ("रेशम का कीड़ा", "रेशम")],
    [("आँख", "देखना"), ("कान", "सुनना"), ("नाक", "सूँघना"), ("जीभ", "चखना"), ("त्वचा", "छूना")],
    [("पक्षी", "घोंसला"), ("शेर", "माँद"), ("मकड़ी", "जाला"), ("घोड़ा", "अस्तबल"), ("मधुमक्खी", "छत्ता"), ("चूहा", "बिल")],
    [("डॉक्टर", "अस्पताल"), ("शिक्षक", "विद्यालय"), ("किसान", "खेत"), ("रसोइया", "रसोई"), ("पायलट", "हवाई जहाज़")],
    [("दर्ज़ी", "सुई"), ("बढ़ई", "आरी"), ("लेखक", "कलम"), ("चित्रकार", "ब्रश"), ("किसान", "हल"), ("नाई", "कैंची")],
    [("भारत", "नई दिल्ली"), ("जापान", "टोक्यो"), ("फ़्रांस", "पेरिस"), ("चीन", "बीजिंग"), ("नेपाल", "काठमांडू")],
    [("मछली", "पानी"), ("ऊँट", "रेगिस्तान"), ("बंदर", "जंगल"), ("पेंगुइन", "बर्फ़")],
    [("दिन", "रात"), ("गर्म", "ठंडा"), ("ऊपर", "नीचे"), ("सच", "झूठ"), ("अमीर", "गरीब"), ("जीत", "हार")],
]
ANALOGY_EN_GROUPS = [
    [("dog", "puppy"), ("cat", "kitten"), ("cow", "calf"), ("hen", "chick"), ("lion", "cub"),
     ("sheep", "lamb"), ("horse", "foal"), ("frog", "tadpole"), ("duck", "duckling"), ("goat", "kid")],
    [("king", "queen"), ("boy", "girl"), ("man", "woman"), ("father", "mother"), ("uncle", "aunt"),
     ("brother", "sister"), ("son", "daughter")],
    [("hot", "cold"), ("big", "small"), ("up", "down"), ("day", "night"), ("fast", "slow"), ("happy", "sad")],
]
NUM_RULES = {"x2": lambda x: 2 * x, "sq": lambda x: x * x, "+5": lambda x: x + 5, "x3": lambda x: 3 * x,
             "cube": lambda x: x ** 3, "sq+1": lambda x: x * x + 1, "x2+1": lambda x: 2 * x + 1}


def g_analogy(level):
    def g(rng):
        t = rng.random()
        if t < 0.4 and level >= 3:
            ops = ["x2", "sq", "+5", "x3"] if level < 5 else list(NUM_RULES)
            op = rng.choice(ops)
            f = NUM_RULES[op]
            a, c, b = rng.sample(range(2, 12), 3)
            ans = f(b)
            # skip if another rule also fits both examples but gives a different answer
            for o, h in NUM_RULES.items():
                if o != op and h(a) == f(a) and h(c) == f(c) and h(b) != ans:
                    return None
            return mcq(f"{a} → {f(a)},  {c} → {f(c)},  {b} → ?", ans, near_numbers(ans, rng, 4) + [f(a) + b - a],
                       hint="पहली दो जोड़ियों का नियम तीसरी पर लगाओ", diff=3 if op in ("cube", "sq+1", "x2+1") else 2,
                       rng=rng)
        groups = ANALOGY_EN_GROUPS if t < 0.7 else ANALOGY_GROUPS
        grp = rng.choice(groups)
        (a1, b1), (a2, b2) = rng.sample(grp, 2)
        wrong = [y for x, y in grp if y != b2] + [x for x, y in grp if x != a2]
        wrong += [y for gg in groups if gg is not grp for x, y in gg]
        return mcq(f"{a1} : {b1} :: {a2} : ?", b2, wrong, hint="पहली जोड़ी का संबंध समझो",
                   diff=1 if level <= 2 else 2, rng=rng,
                   uniq=f"an|{a1}|{a2}")
    return g


# ── coding-decoding ──
def g_coding(level):
    words = ["CAT", "DOG", "SUN", "PEN", "BOOK", "TREE", "FISH", "RAIN", "MILK", "BALL", "STAR", "LAMP",
             "COW", "BAG", "CUP", "DESK", "KITE", "ROSE", "FROG", "SHIP", "NEST", "GOLD", "MOON", "BIRD"]

    def shift(w, k):
        return "".join(AL[(AL.index(c) + k) % 26] for c in w)

    def g(rng):
        k = rng.choice([1, 2] if level < 5 else [1, 2, 3, -1])
        w1, w2 = rng.sample(words, 2)
        if level >= 6 and rng.random() < 0.3:
            c1, c2 = w1[::-1], w2[::-1]
            h = "शब्द उल्टा लिखा गया है"
        else:
            c1, c2 = shift(w1, k), shift(w2, k)
            h = f"हर अक्षर {abs(k)} कदम {'आगे' if k > 0 else 'पीछे'}"
        wrong = [shift(w2, k + 1), shift(w2, k - 1 if k != 1 else 2), w2[::-1], shift(w2[::-1], k), shift(w2, -k)]
        return mcq(f"किसी कोड में {w1} को {c1} लिखते हैं। तो {w2} को कैसे लिखेंगे?", c2, wrong, hint=h, diff=3, rng=rng)
    return g


# ── directions ──
DIRS = ["उत्तर", "पूर्व", "दक्षिण", "पश्चिम"]


def g_direction(level):
    def g(rng):
        d = rng.randint(0, 3)
        n = rng.randint(1, 2 if level < 5 else 3)
        name = rng.choice(NAMES)
        cur = d
        steps = []
        for _ in range(n):
            t = rng.choice(["दाएँ", "बाएँ"] + (["पीछे"] if level >= 5 else []))
            cur = (cur + (1 if t == "दाएँ" else -1 if t == "बाएँ" else 2)) % 4
            steps.append(f"{t} मुड़ता है" if t != "पीछे" else "पीछे मुड़ता है")
        q = f"{name} {DIRS[d]} की ओर मुँह करके खड़ा है। वह " + ", फिर ".join(steps) + "। अब उसका मुँह किस दिशा में है?"
        return mcq(q, DIRS[cur], DIRS, hint="उत्तर से दाएँ = पूर्व, दाएँ = घड़ी की दिशा", diff=2 if n == 1 else 3, rng=rng)
    return g


def g_days_reason(rng):
    i = rng.randint(0, 6)
    t = rng.randint(0, 2)
    if t == 0:
        return mcq(f"अगर परसों {DAYS_HI[i]} है, तो आज कौन सा दिन है?", DAYS_HI[(i - 2) % 7], DAYS_HI,
                   hint="परसों = 2 दिन बाद", diff=2, rng=rng)
    if t == 1:
        return mcq(f"अगर कल {DAYS_HI[i]} था, तो परसों कौन सा दिन होगा?", DAYS_HI[(i + 3) % 7], DAYS_HI,
                   hint="कल → आज → कल → परसों", diff=3, rng=rng)
    n = rng.randint(8, 60)
    return mcq(f"आज {DAYS_HI[i]} है। {n} दिन बाद कौन सा दिन होगा?", DAYS_HI[(i + n) % 7], DAYS_HI,
               hint=f"{n} ÷ 7 का शेषफल जितने दिन आगे गिनो", diff=3, rng=rng)


def g_alphabet(level):
    def g(rng):
        t = rng.randint(0, 3)
        i = rng.randint(0, 25)
        if t == 0:
            return mcq(f"अंग्रेज़ी वर्णमाला में {i + 1}वाँ अक्षर कौन सा है?", AL[i],
                       [AL[j] for j in (i - 1, i + 1, i - 2, i + 2) if 0 <= j < 26] + ["Z", "A"],
                       hint="A=1, B=2, C=3…", diff=2, rng=rng)
        if t == 1:
            return mcq(f"अक्षर '{AL[i]}' वर्णमाला में किस स्थान पर है?", i + 1,
                       [x for x in (i, i + 2, i - 1, i + 3, 27 - (i + 1)) if 0 < x <= 26], hint="A से गिनना शुरू करो",
                       diff=2, rng=rng)
        if t == 2 and level >= 5:
            return mcq(f"उल्टे क्रम में (Z से) '{AL[i]}' किस स्थान पर है?", 26 - i,
                       [x for x in (i + 1, 25 - i, 27 - i, 26 - i + 2) if 0 < x <= 26], hint="उल्टा स्थान = 27 − सीधा स्थान",
                       diff=3, rng=rng)
        if i > 23:
            i = 20
        return mcq(f"{AL[i]} और {AL[i + 2]} के बीच कौन सा अक्षर है?", AL[i + 1],
                   [AL[j] for j in (i, i + 2, i + 3, max(0, i - 1)) if j < 26], hint="क्रम से बोलो", diff=1, rng=rng)
    return g


def g_ranking(rng):
    L, R = rng.randint(2, 25), rng.randint(2, 25)
    name = rng.choice(NAMES)
    if rng.random() < 0.6:
        tot = L + R - 1
        return mcq(f"एक पंक्ति में {name} बाएँ से {L}वें और दाएँ से {R}वें स्थान पर है। पंक्ति में कुल कितने बच्चे हैं?",
                   tot, [L + R, L + R + 1, L + R - 2, abs(L - R) + 1], hint="कुल = बाएँ + दाएँ − 1", diff=3, rng=rng)
    tot = L + R - 1
    return mcq(f"{tot} बच्चों की पंक्ति में {name} बाएँ से {L}वें स्थान पर है। दाएँ से उसका स्थान क्या है?",
               R, [R + 1, R - 1 if R > 1 else R + 2, tot - L, L], hint="दाएँ से = कुल − बाएँ से + 1", diff=3, rng=rng)


RELATIONS = [
    ("{A} के पिता का बेटा {A} का कौन है (अगर {A} लड़की है)?", "भाई", ["बहन", "चाचा", "पिता", "दादा"]),
    ("माँ के भाई को क्या कहते हैं?", "मामा", ["चाचा", "ताऊ", "फूफा", "मौसा"]),
    ("पिता के भाई को क्या कहते हैं?", "चाचा", ["मामा", "मौसा", "फूफा", "नाना"]),
    ("माँ की बहन को क्या कहते हैं?", "मौसी", ["बुआ", "चाची", "मामी", "दादी"]),
    ("पिता की बहन को क्या कहते हैं?", "बुआ", ["मौसी", "मामी", "चाची", "नानी"]),
    ("माँ के पिता को क्या कहते हैं?", "नाना", ["दादा", "चाचा", "मामा", "ताऊ"]),
    ("पिता के पिता को क्या कहते हैं?", "दादा", ["नाना", "मामा", "चाचा", "मौसा"]),
    ("पिता की माँ को क्या कहते हैं?", "दादी", ["नानी", "मौसी", "बुआ", "चाची"]),
    ("माँ की माँ को क्या कहते हैं?", "नानी", ["दादी", "बुआ", "मौसी", "मामी"]),
    ("चाचा के बेटे से आपका क्या रिश्ता है?", "चचेरा भाई", ["सगा भाई", "मामा", "भतीजा", "ममेरा भाई"]),
    ("मामा के बेटे से आपका क्या रिश्ता है?", "ममेरा भाई", ["चचेरा भाई", "भतीजा", "सगा भाई", "फुफेरा भाई"]),
    ("भाई के बेटे को क्या कहते हैं?", "भतीजा", ["भांजा", "पोता", "नाती", "बेटा"]),
    ("बहन के बेटे को क्या कहते हैं?", "भांजा", ["भतीजा", "पोता", "नाती", "देवर"]),
    ("बेटे के बेटे को क्या कहते हैं?", "पोता", ["नाती", "भतीजा", "भांजा", "दामाद"]),
    ("बेटी के बेटे को क्या कहते हैं?", "नाती", ["पोता", "भतीजा", "भांजा", "दामाद"]),
    ("{A}, {B} के पिता का इकलौता बेटा है। {A} का {B} से क्या रिश्ता है (अगर {B} लड़की है)?", "भाई",
     ["पिता", "चाचा", "बेटा", "मामा"]),
    ("{A} की माँ, {B} के पिता की पत्नी है। {B} लड़का है। {B} का {A} से क्या रिश्ता है?", "भाई",
     ["पिता", "मामा", "चाचा", "दादा"]),
]


def g_relation(rng):
    q, c, w = rng.choice(RELATIONS)
    a, b = rng.sample(NAMES, 2)
    return mcq(q.format(A=a, B=b), c, w, hint="परिवार का पेड़ (family tree) बनाकर सोचो", diff=3, rng=rng)


def g_math_symbol(rng):
    ops = {"+": lambda a, b: a + b, "-": lambda a, b: a - b, "×": lambda a, b: a * b}
    s1, s2 = rng.sample(list(ops), 2)
    a, b = rng.randint(3, 15), rng.randint(2, 9)
    ans = ops[s2](a, b)
    return mcq(f"अगर '{s1}' का मतलब '{s2}' हो, तो {a} {s1} {b} = ?", ans,
               [ops[s1](a, b)] + near_numbers(ans, rng, 3, allow_negative=True),
               hint=f"'{s1}' की जगह '{s2}' लगाकर हल करो", diff=3, rng=rng)


def g_count_letters(rng):
    words = ["BANANA", "ELEPHANT", "TOMATO", "COMMITTEE", "BALLOON", "MISSISSIPPI", "PAPAYA", "COCONUT",
             "BUTTERFLY", "APPLE", "UMBRELLA", "TEACHER", "CHOCOLATE", "BOOKKEEPER"]
    w = rng.choice(words)
    ch = rng.choice(sorted(set(w)))
    n = w.count(ch)
    return mcq(f"'{w}' शब्द में अक्षर '{ch}' कितनी बार आया है?", n, [x for x in range(1, 6) if x != n],
               hint="एक-एक अक्षर उंगली से गिनो", diff=1, rng=rng)


def C(cls, key, title, level, content, visual, gen):
    return chapter(cls, S, key, title, level, content, visual, gen)


INTRO = "तर्कशक्ति = सोच-समझकर नियम पहचानना।\nपैटर्न ध्यान से देखो, फिर जवाब चुनो।"
CHAPTERS = [
    C(1, "r1_pattern", "पैटर्न पहचानो 🔴🔵", 1, "रंग और चीज़ें एक क्रम में दोहराई जाती हैं। अगली चीज़ बताओ।", "🔴🔵🔴🔵❓", g_emoji_pattern),
    C(1, "r1_odd", "कौन अलग है?", 1, "चार में से तीन चीज़ें एक जैसी होती हैं, एक अलग।", "🍎🍌🍇🚗", mix((g_odd_one, 1))),
    C(1, "r1_series", "संख्या क्रम", 2, INTRO, "1, 2, 3, ?", g_num_series(1)),
    C(1, "r1_letters", "अक्षर गिनो", 2, "शब्द में एक अक्षर कितनी बार आया — ध्यान से गिनो।", "B A N A N A", g_count_letters),
    C(2, "r2_pattern", "पैटर्न और क्रम", 1, INTRO, "⭐🌙⭐🌙❓", mix((g_emoji_pattern, 1), (g_num_series(2), 1))),
    C(2, "r2_odd", "बेमेल पहचानो", 1, "जो बाकी से अलग हो उसे चुनो।", "🐘🐄🐐🦜", mix((g_odd_one, 3), (lambda r: g_odd_one(r, True), 1))),
    C(2, "r2_analogy", "संबंध (Analogy)", 2, "पहली जोड़ी में जो संबंध है, वही दूसरी में ढूँढो।", "गाय : दूध :: मुर्गी : ?", g_analogy(2)),
    C(2, "r2_alpha", "वर्णमाला क्रम", 2, "A B C D… क्रम याद रखो।", "A _ C", mix((g_letter_series(2), 1), (g_alphabet(2), 1))),
    C(3, "r3_series", "संख्या श्रृंखला", 1, INTRO, "2, 4, 8, 16, ?", g_num_series(3)),
    C(3, "r3_odd", "बेमेल शब्द और संख्या", 1, "तीन में कोई साझा बात होती है, एक में नहीं।", "2, 4, 6, 7",
      mix((g_odd_one, 2), (g_odd_number, 2), (lambda r: g_odd_one(r, True), 1))),
    C(3, "r3_analogy", "सादृश्यता (Analogy)", 2, "a : b :: c : ?", "3 : 9 :: 4 : ?", g_analogy(3)),
    C(3, "r3_alpha", "अक्षर श्रृंखला", 2, "अक्षरों के बीच की दूरी देखो।", "A, C, E, G, ?", mix((g_letter_series(3), 1), (g_alphabet(3), 1))),
    C(3, "r3_direction", "दिशा ज्ञान 🧭", 3, "उत्तर (ऊपर), दक्षिण (नीचे), पूर्व (दाएँ), पश्चिम (बाएँ)।", "🧭 N E S W",
      mix((g_direction(3), 2), (g_days_reason, 1))),
    C(4, "r4_series", "श्रृंखला (Series)", 1, INTRO, "1, 4, 9, 16, ?", mix((g_num_series(4), 2), (g_letter_series(4), 1))),
    C(4, "r4_odd", "वर्गीकरण (Classification)", 1, "समूह से बाहर वाली चीज़ ढूँढो।", "🔍", mix((g_odd_one, 1), (g_odd_number, 1))),
    C(4, "r4_analogy", "सादृश्यता", 2, "संबंध पहचानो।", "::", g_analogy(4)),
    C(4, "r4_coding", "कोडिंग-डिकोडिंग 🔐", 3, "अक्षरों को नियम से बदलकर कोड बनता है।\nCAT → DBU (हर अक्षर +1)", "CAT → DBU", g_coding(4)),
    C(4, "r4_direction", "दिशा और दिन", 3, "दाएँ मुड़ना = घड़ी की सुई की दिशा।", "🧭", mix((g_direction(4), 1), (g_days_reason, 1))),
    C(4, "r4_rank", "क्रम और स्थान (Ranking)", 3, "कुल = बाएँ से स्थान + दाएँ से स्थान − 1", "🧍🧍🧍🧍", g_ranking),
    C(5, "r5_series", "श्रृंखला (कठिन)", 1, INTRO, "1, 1, 2, 3, 5, ?", mix((g_num_series(5), 2), (g_letter_series(5), 1))),
    C(5, "r5_analogy", "सादृश्यता और वर्गीकरण", 2, "संबंध और समूह पहचानो।", "::", mix((g_analogy(5), 2), (g_odd_number, 1), (g_odd_one, 1))),
    C(5, "r5_coding", "कोडिंग-डिकोडिंग", 2, "कोड का नियम पहचानो।", "🔐", g_coding(5)),
    C(5, "r5_direction", "दिशा ज्ञान", 3, "हर मोड़ पर नई दिशा लिखते जाओ।", "🧭", g_direction(5)),
    C(5, "r5_relation", "रक्त संबंध (Relations) 👨‍👩‍👧", 3, "परिवार के रिश्ते पहचानो।", "👨‍👩‍👧‍👦", g_relation),
    C(5, "r5_rank", "क्रम, दिन और वर्णमाला", 3, "स्थान, दिन और अक्षरों पर सवाल।", "📅🔤",
      mix((g_ranking, 1), (g_days_reason, 1), (g_alphabet(5), 1))),
    C(6, "r6_series", "श्रृंखला (Series)", 1, INTRO, "2, 5, 11, 23, ?", mix((g_num_series(6), 2), (g_letter_series(6), 1))),
    C(6, "r6_analogy", "सादृश्यता और वर्गीकरण", 2, "संबंध पहचानो।", "::", mix((g_analogy(6), 2), (g_odd_number, 1))),
    C(6, "r6_coding", "कोडिंग-डिकोडिंग", 2, "शिफ़्ट या उल्टा लिखना — नियम खोजो।", "🔐", g_coding(6)),
    C(6, "r6_direction", "दिशा और दूरी", 3, "हर मोड़ ध्यान से गिनो।", "🧭", g_direction(6)),
    C(6, "r6_relation", "रक्त संबंध", 3, "रिश्तों का पेड़ बनाओ।", "🌳", g_relation),
    C(6, "r6_math", "गणितीय संक्रियाएँ", 3, "चिह्न बदलकर हल करो।", "+ → ×", mix((g_math_symbol, 2), (g_ranking, 1), (g_days_reason, 1))),
]
