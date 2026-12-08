"""English — Class 1–6 vocabulary & grammar generators."""
import string
from .common import mcq, chapter, which_is, en_number, DAYS_EN, MONTHS_EN

S = "english"
AL = string.ascii_uppercase

PICS = [("🍎", "Apple"), ("🍌", "Banana"), ("🥭", "Mango"), ("🍇", "Grapes"), ("🍊", "Orange"), ("🍉", "Watermelon"),
        ("🐘", "Elephant"), ("🐄", "Cow"), ("🐶", "Dog"), ("🐱", "Cat"), ("🦁", "Lion"), ("🐯", "Tiger"), ("🐒", "Monkey"),
        ("🐴", "Horse"), ("🐟", "Fish"), ("🦆", "Duck"), ("🐸", "Frog"), ("🦜", "Parrot"), ("🐍", "Snake"), ("🐭", "Rat"),
        ("🚗", "Car"), ("🚌", "Bus"), ("🚲", "Cycle"), ("✈️", "Aeroplane"), ("🚂", "Train"), ("⛵", "Boat"),
        ("☀️", "Sun"), ("🌙", "Moon"), ("⭐", "Star"), ("🌳", "Tree"), ("🌸", "Flower"), ("🏠", "House"),
        ("📚", "Book"), ("✏️", "Pencil"), ("⚽", "Ball"), ("🪁", "Kite"), ("🥚", "Egg"), ("🥛", "Milk"),
        ("🔔", "Bell"), ("🕐", "Clock"), ("👓", "Glasses"), ("☂️", "Umbrella"), ("🪑", "Chair"), ("🥕", "Carrot"),
        ("🍅", "Tomato"), ("🐢", "Tortoise"), ("🦋", "Butterfly"), ("🐝", "Bee"), ("🐑", "Sheep"), ("🐫", "Camel")]

SOUNDS = [("Dog", "barks"), ("Cat", "mews"), ("Cow", "moos"), ("Lion", "roars"), ("Duck", "quacks"),
          ("Horse", "neighs"), ("Sheep", "bleats"), ("Snake", "hisses"), ("Frog", "croaks"), ("Bee", "buzzes"),
          ("Donkey", "brays"), ("Owl", "hoots"), ("Elephant", "trumpets"), ("Crow", "caws"), ("Monkey", "chatters"),
          ("Pig", "grunts"), ("Hen", "clucks"), ("Wolf", "howls"), ("Mouse", "squeaks"), ("Bird", "chirps")]

YOUNG = [("Dog", "Puppy"), ("Cat", "Kitten"), ("Cow", "Calf"), ("Hen", "Chick"), ("Lion", "Cub"), ("Sheep", "Lamb"),
         ("Horse", "Foal"), ("Frog", "Tadpole"), ("Duck", "Duckling"), ("Goat", "Kid"), ("Deer", "Fawn"),
         ("Kangaroo", "Joey"), ("Butterfly", "Caterpillar"), ("Pig", "Piglet"), ("Swan", "Cygnet"), ("Owl", "Owlet")]

COLOURS = [("🔴", "Red"), ("🔵", "Blue"), ("🟢", "Green"), ("🟡", "Yellow"), ("⚫", "Black"), ("⚪", "White"),
           ("🟠", "Orange"), ("🟣", "Purple"), ("🟤", "Brown")]
COLOUR_THINGS = [("The colour of grass is", "green"), ("The colour of the sky is", "blue"),
                 ("The colour of milk is", "white"), ("The colour of a ripe banana is", "yellow"),
                 ("The colour of coal is", "black"), ("The colour of blood is", "red"),
                 ("The colour of a crow is", "black"), ("The colour of a tomato is", "red"),
                 ("The colour of a parrot is", "green"), ("The colour of snow is", "white")]

OPP = [("big", "small"), ("hot", "cold"), ("up", "down"), ("day", "night"), ("fast", "slow"), ("happy", "sad"),
       ("tall", "short"), ("open", "close"), ("in", "out"), ("good", "bad"), ("light", "dark"), ("old", "new"),
       ("rich", "poor"), ("clean", "dirty"), ("wet", "dry"), ("full", "empty"), ("thick", "thin"), ("hard", "soft"),
       ("early", "late"), ("near", "far"), ("push", "pull"), ("buy", "sell"), ("give", "take"), ("win", "lose"),
       ("come", "go"), ("laugh", "cry"), ("strong", "weak"), ("heavy", "light"), ("inside", "outside"),
       ("before", "after"), ("first", "last"), ("sweet", "sour"), ("true", "false"), ("friend", "enemy"),
       ("brave", "coward"), ("above", "below"), ("start", "finish"), ("question", "answer"), ("love", "hate"),
       ("arrive", "depart"), ("accept", "reject"), ("ancient", "modern"), ("increase", "decrease"),
       ("victory", "defeat"), ("import", "export"), ("maximum", "minimum"), ("expand", "contract"),
       ("generous", "selfish"), ("polite", "rude"), ("success", "failure"), ("wide", "narrow"),
       ("deep", "shallow"), ("loud", "quiet"), ("sharp", "blunt"), ("always", "never"), ("remember", "forget")]

PLURAL_S = [("cat", "cats"), ("dog", "dogs"), ("book", "books"), ("pen", "pens"), ("bag", "bags"), ("tree", "trees"),
            ("girl", "girls"), ("boy", "boys"), ("cow", "cows"), ("car", "cars"), ("hat", "hats"), ("egg", "eggs"),
            ("apple", "apples"), ("chair", "chairs"), ("kite", "kites"), ("star", "stars"), ("ball", "balls"),
            ("flower", "flowers"), ("toy", "toys"), ("day", "days"), ("key", "keys"), ("door", "doors")]
PLURAL_ES = [("box", "boxes"), ("bus", "buses"), ("dish", "dishes"), ("glass", "glasses"), ("fox", "foxes"),
             ("watch", "watches"), ("bench", "benches"), ("brush", "brushes"), ("class", "classes"),
             ("potato", "potatoes"), ("tomato", "tomatoes"), ("match", "matches")]
PLURAL_IES = [("baby", "babies"), ("lady", "ladies"), ("city", "cities"), ("story", "stories"), ("fly", "flies"),
              ("puppy", "puppies"), ("family", "families"), ("party", "parties"), ("cherry", "cherries"),
              ("country", "countries"), ("butterfly", "butterflies")]
PLURAL_IRR = [("man", "men"), ("woman", "women"), ("child", "children"), ("foot", "feet"), ("tooth", "teeth"),
              ("mouse", "mice"), ("goose", "geese"), ("ox", "oxen"), ("sheep", "sheep"), ("deer", "deer"),
              ("knife", "knives"), ("leaf", "leaves"), ("wife", "wives"), ("wolf", "wolves"), ("half", "halves"),
              ("calf", "calves"), ("life", "lives"), ("loaf", "loaves"), ("person", "people")]

GENDER = [("boy", "girl"), ("man", "woman"), ("king", "queen"), ("father", "mother"), ("brother", "sister"),
          ("son", "daughter"), ("uncle", "aunt"), ("husband", "wife"), ("prince", "princess"), ("lion", "lioness"),
          ("tiger", "tigress"), ("hero", "heroine"), ("actor", "actress"), ("nephew", "niece"), ("grandfather", "grandmother"),
          ("horse", "mare"), ("dog", "bitch"), ("cock", "hen"), ("gentleman", "lady"), ("host", "hostess"),
          ("waiter", "waitress"), ("emperor", "empress"), ("monk", "nun"), ("bull", "cow"), ("drake", "duck"),
          ("god", "goddess"), ("poet", "poetess"), ("sir", "madam"), ("headmaster", "headmistress"), ("bridegroom", "bride")]
GENDER = [g for g in GENDER if g != ("dog", "bitch")]   # keep it child-friendly

VERBS = [  # base, s-form, past, past-participle, ing
    ("go", "goes", "went", "gone", "going"), ("eat", "eats", "ate", "eaten", "eating"),
    ("write", "writes", "wrote", "written", "writing"), ("play", "plays", "played", "played", "playing"),
    ("run", "runs", "ran", "run", "running"), ("sing", "sings", "sang", "sung", "singing"),
    ("drink", "drinks", "drank", "drunk", "drinking"), ("see", "sees", "saw", "seen", "seeing"),
    ("take", "takes", "took", "taken", "taking"), ("come", "comes", "came", "come", "coming"),
    ("read", "reads", "read", "read", "reading"), ("swim", "swims", "swam", "swum", "swimming"),
    ("cook", "cooks", "cooked", "cooked", "cooking"), ("walk", "walks", "walked", "walked", "walking"),
    ("help", "helps", "helped", "helped", "helping"), ("jump", "jumps", "jumped", "jumped", "jumping"),
    ("draw", "draws", "drew", "drawn", "drawing"), ("fly", "flies", "flew", "flown", "flying"),
    ("buy", "buys", "bought", "bought", "buying"), ("sleep", "sleeps", "slept", "slept", "sleeping"),
    ("teach", "teaches", "taught", "taught", "teaching"), ("catch", "catches", "caught", "caught", "catching"),
    ("speak", "speaks", "spoke", "spoken", "speaking"), ("give", "gives", "gave", "given", "giving"),
    ("make", "makes", "made", "made", "making"), ("sit", "sits", "sat", "sat", "sitting"),
    ("wash", "washes", "washed", "washed", "washing"), ("dance", "dances", "danced", "danced", "dancing"),
    ("study", "studies", "studied", "studied", "studying"), ("carry", "carries", "carried", "carried", "carrying"),
    ("break", "breaks", "broke", "broken", "breaking"), ("choose", "chooses", "chose", "chosen", "choosing"),
    ("forget", "forgets", "forgot", "forgotten", "forgetting"), ("grow", "grows", "grew", "grown", "growing"),
    ("throw", "throws", "threw", "thrown", "throwing"),
    ("begin", "begins", "began", "begun", "beginning"), ("tell", "tells", "told", "told", "telling"),
    ("find", "finds", "found", "found", "finding"), ("bring", "brings", "brought", "brought", "bringing"),
]
# objects that fit each verb in a sentence
VERB_OBJ = {"go": "to school", "eat": "an apple", "write": "a letter", "play": "cricket", "run": "in the park",
            "sing": "a song", "drink": "milk", "see": "the birds", "take": "the bus", "come": "home",
            "read": "a book", "swim": "in the river", "cook": "rice", "walk": "to the market", "help": "the old man",
            "jump": "over the wall", "draw": "a picture", "fly": "a kite", "buy": "vegetables", "sleep": "early",
            "teach": "English", "catch": "the ball", "speak": "Hindi", "give": "water to the plants", "make": "tea",
            "sit": "on the bench", "wash": "the clothes", "dance": "on the stage", "study": "maths",
            "carry": "the bag", "break": "the stick", "choose": "a red pen", "forget": "the keys", "grow": "vegetables",
            "know": "the answer", "throw": "the ball", "begin": "the work", "tell": "a story", "find": "the book",
            "bring": "the lunch box"}

SYN = [("big", "large"), ("small", "little"), ("happy", "glad"), ("fast", "quick"), ("begin", "start"),
       ("end", "finish"), ("shut", "close"), ("sad", "unhappy"), ("smart", "clever"), ("pretty", "beautiful"),
       ("gift", "present"), ("wealthy", "rich"), ("tiny", "small"), ("huge", "enormous"), ("brave", "courageous"),
       ("answer", "reply"), ("ask", "enquire"), ("buy", "purchase"), ("help", "assist"), ("near", "close"),
       ("angry", "furious"), ("scared", "afraid"), ("easy", "simple"), ("hard", "difficult"), ("shout", "yell"),
       ("look", "see"), ("speak", "talk"), ("mistake", "error"), ("choose", "select"), ("friend", "companion"),
       ("fix", "repair"), ("strong", "powerful"), ("hurry", "rush"), ("cold", "chilly"), ("quiet", "silent"),
       ("journey", "trip"), ("student", "pupil"), ("aim", "goal"), ("kind", "gentle"), ("wise", "intelligent")]

A_AN = ["apple", "egg", "ice cream", "orange", "umbrella", "elephant", "owl", "ant", "inkpot", "onion", "hour",
        "honest man", "aeroplane", "igloo", "engine", "eagle", "idea", "ox", "island", "arrow"]
A_ONLY = ["ball", "cat", "dog", "book", "pen", "boy", "girl", "car", "tree", "house", "kite", "table", "uniform",
          "university", "one-rupee coin", "horse", "monkey", "lion", "banana", "mango", "cup", "bus", "zebra", "year"]

COLLECTIVE = [("a ___ of cows", "herd"), ("a ___ of birds", "flock"),
              ("a ___ of fish", "school"), ("a ___ of bees", "swarm"), ("a ___ of lions", "pride"),
              ("a ___ of wolves", "pack"), ("a ___ of grapes", "bunch"), ("a ___ of keys", "bunch"),
              ("a ___ of soldiers", "army"), ("a ___ of players", "team"),
              ("a ___ of books", "library"), ("a ___ of stars", "galaxy"), ("a ___ of ships", "fleet"),
              ("a ___ of singers", "choir"), ("a ___ of students", "class"), ("a ___ of mountains", "range"),
              ("a ___ of cards", "pack"), ("a ___ of thieves", "gang"),
              ("a ___ of people", "crowd"), ("a ___ of puppies", "litter"), ("a ___ of monkeys", "troop")]

COMPAR = [("big", "bigger", "biggest"), ("small", "smaller", "smallest"), ("tall", "taller", "tallest"),
          ("fast", "faster", "fastest"), ("happy", "happier", "happiest"), ("good", "better", "best"),
          ("bad", "worse", "worst"), ("hot", "hotter", "hottest"), ("long", "longer", "longest"),
          ("heavy", "heavier", "heaviest"), ("beautiful", "more beautiful", "most beautiful"),
          ("young", "younger", "youngest"), ("old", "older", "oldest"), ("easy", "easier", "easiest"),
          ("thin", "thinner", "thinnest"), ("bright", "brighter", "brightest"), ("strong", "stronger", "strongest"),
          ("careful", "more careful", "most careful")]

ONEWORD = [("A person who writes poems", "poet"), ("A person who treats sick people", "doctor"),
           ("A person who teaches in a school", "teacher"), ("A place where books are kept", "library"),
           ("A person who grows crops", "farmer"), ("A place where we see animals", "zoo"),
           ("A person who flies an aeroplane", "pilot"), ("A person who repairs shoes", "cobbler"),
           ("A person who stitches clothes", "tailor"), ("A place where aeroplanes land", "airport"),
           ("A person who sells vegetables", "greengrocer"), ("A person who makes things from wood", "carpenter"),
           ("A place where we worship", "temple"), ("A person who draws pictures", "artist"),
           ("A person who cannot see", "blind"), ("A book of word meanings", "dictionary"),
           ("A house made of ice", "igloo"), ("A child whose parents are dead", "orphan"),
           ("Animals that eat only plants", "herbivores"), ("Animals that eat only flesh", "carnivores"),
           ("A place where medicines are sold", "pharmacy"), ("A period of ten years", "decade"),
           ("A period of hundred years", "century"), ("One who goes on foot", "pedestrian"),
           ("A person who looks after a garden", "gardener"), ("A place where milk is kept and processed", "dairy")]

MEANING = [("सेब", "apple"), ("पानी", "water"), ("किताब", "book"), ("घर", "house"), ("पेड़", "tree"),
           ("आसमान", "sky"), ("सूरज", "sun"), ("चाँद", "moon"), ("दोस्त", "friend"), ("स्कूल", "school"),
           ("खिड़की", "window"), ("दरवाज़ा", "door"), ("कुर्सी", "chair"), ("मेज़", "table"), ("दूध", "milk"),
           ("रोटी", "bread"), ("चावल", "rice"), ("हाथ", "hand"), ("पैर", "leg"), ("आँख", "eye"),
           ("नाक", "nose"), ("कान", "ear"), ("बाल", "hair"), ("माँ", "mother"), ("पिता", "father"),
           ("भाई", "brother"), ("बहन", "sister"), ("खेत", "field"), ("किसान", "farmer"), ("नदी", "river"),
           ("पहाड़", "mountain"), ("बादल", "cloud"), ("बारिश", "rain"), ("हवा", "air"), ("आग", "fire"),
           ("फूल", "flower"), ("पत्ता", "leaf"), ("चिड़िया", "bird"), ("मछली", "fish"), ("गाय", "cow"),
           ("लाल", "red"), ("हरा", "green"), ("नीला", "blue"), ("पीला", "yellow"), ("सुबह", "morning"),
           ("रात", "night"), ("आज", "today"), ("सप्ताह", "week"), ("साल", "year"),
           ("बड़ा", "big"), ("छोटा", "small"), ("ठंडा", "cold"), ("गरम", "hot"), ("खुश", "happy"),
           ("दौड़ना", "run"), ("खाना", "eat"), ("पीना", "drink"), ("लिखना", "write"), ("पढ़ना", "read")]

RHYME = [("cat", ["hat", "bat", "mat", "rat"]), ("ball", ["tall", "wall", "call", "fall"]),
         ("sun", ["fun", "run", "bun", "gun"]), ("cake", ["lake", "make", "bake", "take"]),
         ("king", ["ring", "sing", "wing", "thing"]), ("star", ["car", "jar", "far", "bar"]),
         ("bed", ["red", "fed", "led", "shed"]), ("pen", ["hen", "ten", "men", "den"]),
         ("light", ["kite", "night", "bite", "white"]), ("book", ["cook", "look", "hook", "took"]),
         ("dog", ["log", "fog", "frog", "jog"]), ("fish", ["dish", "wish"]), ("bee", ["tree", "see", "free", "tea"]),
         ("goat", ["boat", "coat", "float"]), ("mouse", ["house", "blouse"]), ("rain", ["train", "pain", "chain"])]

POS = {"noun": ["table", "Delhi", "river", "teacher", "happiness", "book", "Ravi", "mountain", "honesty", "city"],
       "verb": ["run", "write", "jump", "sing", "think", "eat", "climb", "speak", "swim", "arrive"],
       "adjective": ["beautiful", "tall", "clever", "green", "honest", "tiny", "brave", "soft", "noisy", "shiny"],
       "adverb": ["quickly", "slowly", "loudly", "happily", "carefully", "softly", "bravely", "neatly", "silently", "always"],
       "pronoun": ["he", "she", "they", "we", "it", "you", "them", "us", "him", "her"]}

SPELL = ["school", "friend", "because", "beautiful", "elephant", "teacher", "family", "people", "animal", "yellow",
         "orange", "picture", "garden", "window", "morning", "doctor", "flower", "breakfast", "together", "banana",
         "believe", "receive", "February", "Wednesday", "library", "government", "different", "necessary", "tomorrow",
         "address", "beginning", "knowledge", "February", "vegetable", "chocolate", "umbrella", "exercise", "calendar",
         "separate", "committee", "grammar", "sentence", "language", "weather", "answer", "height", "quiet"]


def misspell(w, rng):
    outs = set()
    vow = "aeiou"
    for _ in range(40):
        t = rng.randint(0, 4)
        i = rng.randint(1, len(w) - 2)
        if t == 0:
            s = w[:i] + w[i + 1:]
        elif t == 1:
            s = w[:i] + w[i] + w[i:]
        elif t == 2 and i < len(w) - 1:
            s = w[:i] + w[i + 1] + w[i] + w[i + 2:]
        elif t == 3 and w[i].lower() in vow:
            s = w[:i] + rng.choice([v for v in vow if v != w[i].lower()]) + w[i + 1:]
        else:
            s = w[:i] + rng.choice("aeioulnrst") + w[i + 1:]
        if s != w:
            outs.add(s)
        if len(outs) >= 5:
            break
    return list(outs)


# ── generators ──
def g_letter(rng):
    t = rng.randint(0, 3)
    i = rng.randint(1, 24)
    if t == 0:
        return mcq(f"Which letter comes after {AL[i]}?", AL[i + 1], [AL[i - 1], AL[i], AL[min(25, i + 2)], AL[max(0, i - 2)]],
                   hint="A B C D… say it aloud", diff=1, rng=rng)
    if t == 1:
        return mcq(f"Which letter comes before {AL[i]}?", AL[i - 1], [AL[i + 1], AL[i], AL[min(25, i + 2)], AL[max(0, i - 2)]],
                   hint="Go one step back", diff=1, rng=rng)
    if t == 2:
        return mcq(f"What is the small letter of '{AL[i]}'?", AL[i].lower(),
                   [AL[j].lower() for j in (i - 1, i + 1, (i + 5) % 26, (i + 13) % 26)], hint="Capital → small", diff=1, rng=rng)
    e, w = rng.choice(PICS)
    return mcq(f"{e} {'_' * len(w)}  — This word starts with which letter?", w[0],
               [c for c in AL if c != w[0]], hint=f"Say the word: {w}", spoken=f"{w} starts with which letter?",
               diff=1, rng=rng)


def g_pic_word(rng):
    e, w = rng.choice(PICS)
    return mcq(f"What is this? {e}", w, [x for _, x in PICS if x != w], hint="Look at the picture carefully",
               spoken="What is this?", diff=1, rng=rng)


def g_missing(rng):
    _, w = rng.choice(PICS)
    w = w.lower()
    if len(w) < 4:
        return None
    i = rng.randint(1, len(w) - 1)
    q = w[:i] + "_" + w[i + 1:]
    pool = "aeiou" if w[i] in "aeiou" else "bcdfghklmnprstvw"
    return mcq(f"Fill the missing letter: {q}", w[i], [c for c in pool if c != w[i]],
               hint="Say the word slowly", diff=1, rng=rng)


def g_colour(rng):
    if rng.random() < 0.5:
        e, c = rng.choice(COLOURS)
        return mcq(f"Which colour is this? {e}", c, [x for _, x in COLOURS], hint="रंग पहचानो", diff=1, rng=rng)
    s, c = rng.choice(COLOUR_THINGS)
    return mcq(f"{s} ______.", c, ["red", "blue", "green", "yellow", "black", "white", "pink", "brown"],
               hint="Think of the real thing", diff=1, rng=rng)


def g_sound(rng):
    a, s = rng.choice(SOUNDS)
    if rng.random() < 0.6:
        return mcq(f"A {a.lower()} ______.", s, [x for _, x in SOUNDS], hint="Animal sounds", diff=1, rng=rng)
    b, y = rng.choice(YOUNG)
    return mcq(f"The young one of a {b.lower()} is called a ______.", y, [x for _, x in YOUNG],
               hint="Baby animals have special names", diff=2, rng=rng)


def g_number_words(rng):
    n = rng.randint(1, 20)
    if rng.random() < 0.5:
        return mcq(f"How do we write {n} in words?", en_number(n),
                   [en_number(x) for x in range(0, 21) if x != n], hint="Count one, two, three…", diff=1, rng=rng)
    return mcq(f"'{en_number(n)}' means which number?", n, [x for x in range(1, 21) if x != n],
               hint="Read the word carefully", diff=1, rng=rng)


def g_opposite(hard):
    bank = OPP if hard else OPP[:34]

    def g(rng):
        a, b = rng.choice(bank)
        if rng.random() < 0.5:
            a, b = b, a
        rel = {y for x, y in OPP if x == a} | {x for x, y in OPP if y == a} | {a}
        return mcq(f"What is the opposite of '{a}'?", b, [x for p in bank for x in p if x not in rel],
                   hint="Opposite = उल्टा", diff=2 if hard else 1, rng=rng)
    return g


def g_plural(level):
    bank = PLURAL_S + (PLURAL_ES if level >= 2 else []) + (PLURAL_IES + PLURAL_IRR if level >= 3 else [])

    def wrongs(s):
        return [s + "s", s + "es", s + "ies" if s.endswith("y") else s + "en", s[:-1] + "ies" if len(s) > 2 else s + "z",
                s + "ves" if not s.endswith("f") else s[:-1] + "fs", s]

    def g(rng):
        s, p = rng.choice(bank)
        if rng.random() < 0.8:
            return mcq(f"What is the plural of '{s}'?", p, wrongs(s), hint="One → many", diff=1 if (s, p) in PLURAL_S else (2 if (s, p) in PLURAL_ES else 3), rng=rng)
        return mcq(f"What is the singular of '{p}'?", s, [x for x, _ in bank if x != s] + [p],
                   hint="Many → one", diff=2, rng=rng)
    return g


def g_gender(rng):
    m, f = rng.choice(GENDER)
    if rng.random() < 0.5:
        return mcq(f"What is the feminine of '{m}'?", f, [y for _, y in GENDER if y != f] + [m],
                   hint="Masculine → Feminine", diff=2, rng=rng)
    return mcq(f"What is the masculine of '{f}'?", m, [x for x, _ in GENDER if x != m] + [f],
               hint="Feminine → Masculine", diff=2, rng=rng)


def g_is_am_are(rng):
    subj = [("I", "am"), ("He", "is"), ("She", "is"), ("It", "is"), ("We", "are"), ("They", "are"), ("You", "are"),
            ("Ravi", "is"), ("The children", "are"), ("My mother", "is"), ("The birds", "are"), ("The cat", "is"),
            ("Sita and Gita", "are"), ("The sun", "is")]
    comp = ["happy", "in the garden", "playing", "at school", "very kind", "hungry", "tired", "ready", "busy", "outside"]
    s, v = rng.choice(subj)
    c = rng.choice(comp)
    return mcq(f"{s} ___ {c}.", v, ["am", "is", "are", "be", "was"], hint="I → am, He/She/It → is, We/They/You → are",
               diff=1, rng=rng)


def g_a_an(rng):
    if rng.random() < 0.5:
        w, right, wrong = rng.choice(A_AN), "an", "a"
    else:
        w, right, wrong = rng.choice(A_ONLY), "a", "an"
    others = rng.sample([x for x in A_AN if x != w], 2) + rng.sample([x for x in A_ONLY if x != w], 2)
    bad = [f"{wrong} {w}"] + [f"a {x}" for x in others[:2]] + [f"an {x}" for x in others[2:]]
    hard = w in ("hour", "honest man", "uniform", "university", "one-rupee coin")
    r = mcq("Which one is correct?", f"{right} {w}", [bad[0]] + bad[1:], hint="Vowel SOUND (a, e, i, o, u) → an",
            diff=2 if hard else 1, rng=rng)
    if r:
        r["options"] = r["options"]  # distractors: 'a ' + vowel-word / 'an ' + consonant-word are always wrong
        r["uniq"] = "a_an|" + "|".join(sorted(r["options"]))
    return r


def g_past(rng):
    b, s, p, pp, ing = rng.choice(VERBS)
    return mcq(f"What is the past tense of '{b}'?", p, [b + "ed", s, ing, pp if pp != p else b + "d", b + "t"],
               hint="Yesterday I ___", diff=2, rng=rng)


def g_pronoun(rng):
    items = [("Ravi is my friend. ___ is kind.", "He", ["She", "They", "Him"]),
             ("Sita is a doctor. ___ helps people.", "She", ["He", "Her", "They"]),
             ("The dog is barking. ___ is hungry.", "It", ["They", "We", "Them"]),
             ("Aman and I are friends. ___ play together.", "We", ["They", "He", "Us"]),
             ("The boys are playing. ___ are happy.", "They", ["He", "It", "Them"]),
             ("This book belongs to me. It is ___.", "mine", ["my", "me", "I"]),
             ("Rahul is here. Give the bag to ___.", "him", ["he", "his", "she"]),
             ("Meena is crying. Please help ___.", "her", ["she", "hers", "him"]),
             ("The children are here. Please call ___.", "them", ["they", "their", "it"]),
             ("I washed ___ hands.", "my", ["mine", "me", "I"]),
             ("The boys cleaned ___ room.", "their", ["them", "they", "his"]),
             ("She and ___ went to the market.", "I", ["me", "my", "mine"]),
             ("Neha and Ravi are my friends. I like ___.", "them", ["they", "their", "it"]),
             ("You and I are a team. ___ will win.", "We", ["Us", "They", "Our"])]
    q, a, w = rng.choice(items)
    return mcq(f"Choose the correct pronoun: {q}", a, w, hint="Pronoun is used in place of a noun", diff=2, rng=rng)


def g_tense(level):
    subjects = [("I", "1s"), ("He", "3"), ("She", "3"), ("We", "p"), ("They", "p"), ("Ravi", "3"), ("My sister", "3"),
                ("The children", "p"), ("You", "p"), ("Aman and Neha", "p")]
    kinds = ["simple_present", "simple_past"] + (["present_cont", "future", "present_perfect"] if level >= 6 else ["future"])

    def g(rng):
        b, s3, p, pp, ing = rng.choice(VERBS)
        obj = VERB_OBJ[b]
        sub, typ = rng.choice(subjects)
        k = rng.choice(kinds)
        if k == "simple_present":
            ans = s3 if typ == "3" else b
            sent = f"{sub} ___ {obj} every day."
        elif k == "simple_past":
            ans = p
            sent = f"{sub} ___ {obj} yesterday."
        elif k == "future":
            ans = f"will {b}"
            sent = f"{sub} ___ {obj} tomorrow."
        elif k == "present_cont":
            be = "am" if sub == "I" else ("is" if typ == "3" else "are")
            ans = f"{be} {ing}"
            sent = f"Look! {sub} ___ {obj} now."
        else:
            hv = "has" if typ == "3" else "have"
            ans = f"{hv} {pp}"
            sent = f"{sub} ___ {obj} many times."
        wrongs = [b, s3, p, ing, f"will {b}", f"is {ing}", f"are {ing}", f"has {pp}", f"have {pp}", pp, f"was {ing}"]
        return mcq(f"Fill in the blank: {sent}", ans, wrongs,
                   hint="Look at the time word: every day / yesterday / tomorrow / now", diff=2 if level < 6 else 3, rng=rng)
    return g


def _related(word, bank):
    """all words linked to `word` through the pair bank (transitive)."""
    seen, todo = {word}, [word]
    while todo:
        w = todo.pop()
        for x, y in bank:
            for u, v in ((x, y), (y, x)):
                if u == w and v not in seen:
                    seen.add(v)
                    todo.append(v)
    return seen


def g_synonym(rng):
    a, b = rng.choice(SYN)
    if rng.random() < 0.5:
        a, b = b, a
    rel = _related(a, SYN)
    return mcq(f"Choose the word with the SAME meaning as '{a}'.", b,
               [x for p in SYN for x in p if x not in rel] + [y for x, y in OPP if x == a],
               hint="Synonym = समानार्थी शब्द", diff=2, rng=rng)


def g_collective(rng):
    q, a = rng.choice(COLLECTIVE)
    return mcq(f"Collective noun: {q}", a, [y for _, y in COLLECTIVE if y != a], hint="A group name", diff=2, rng=rng)


def g_compare(rng):
    b, c, s = rng.choice(COMPAR)
    t = rng.randint(0, 2)
    if t == 0:
        return mcq(f"Ravi is ___ than Aman. ({b})", c, [b, s, "more " + b if not c.startswith("more") else b + "er", "most " + b],
                   hint="than → comparative (-er / more)", diff=2, rng=rng)
    if t == 1:
        return mcq(f"This is the ___ one in the class. ({b})", s, [b, c, b + "est" if not s.endswith("est") else "more " + b,
                                                                  "most " + c], hint="the … of all → superlative (-est / most)",
                   diff=3, rng=rng)
    return mcq(f"Comparative degree of '{b}' is:", c, [s, b, b + "er" if c != b + "er" else "more " + b, "most " + b],
               hint="big → bigger → biggest", diff=2, rng=rng)


def g_oneword(rng):
    d, w = rng.choice(ONEWORD)
    return mcq(f"One word for: '{d}'", w, [y for _, y in ONEWORD if y != w], hint="Think of the person/place", diff=2, rng=rng)


def g_meaning(rng):
    h, e = rng.choice(MEANING)
    if rng.random() < 0.6:
        return mcq(f"'{h}' को English में क्या कहते हैं?", e, [y for _, y in MEANING if y != e], hint="Hindi → English",
                   diff=1, rng=rng)
    return mcq(f"'{e}' का हिंदी अर्थ क्या है?", h, [x for x, _ in MEANING if x != h], hint="English → Hindi", diff=1, rng=rng)


def g_rhyme(rng):
    w, rs = rng.choice(RHYME)
    ans = rng.choice(rs)
    others = [x for ww, rr in RHYME if ww != w for x in [ww] + rr]
    return mcq(f"Which word rhymes with '{w}'?", ans, others, hint="Same ending sound", diff=1, rng=rng)


def g_spelling(rng):
    w = rng.choice(SPELL)
    wr = misspell(w, rng)
    r = mcq("Choose the correct spelling:", w, wr, hint="Say it slowly, letter by letter", diff=2 if len(w) < 8 else 3, rng=rng)
    if r:
        r["uniq"] = "spell|" + w + "|" + "|".join(sorted(r["options"]))
    return r


def g_pos(rng):
    cat = rng.choice(list(POS))
    return which_is(rng, POS, cat, f"Which of these words is a {cat.upper()}?",
                    hint="Noun = naming word, Verb = action word, Adjective = describing word", diff=3)


def g_days_months(rng):
    if rng.random() < 0.5:
        i = rng.randint(0, 6)
        return mcq(f"Which day comes after {DAYS_EN[i]}?", DAYS_EN[(i + 1) % 7], DAYS_EN, hint="Monday, Tuesday, …", diff=1, rng=rng)
    i = rng.randint(0, 11)
    return mcq(f"Which month comes after {MONTHS_EN[i]}?", MONTHS_EN[(i + 1) % 12], MONTHS_EN, hint="January, February, …",
               diff=1, rng=rng)


def mix(*weighted):
    gens = [g for g, _ in weighted]
    ws = [w for _, w in weighted]
    return lambda rng: rng.choices(gens, weights=ws, k=1)[0](rng)


def C(cls, key, title, level, content, visual, gen):
    return chapter(cls, S, key, title, level, content, visual, gen)


CHAPTERS = [
    C(1, "e1_alpha", "Alphabet (ABC)", 1, "There are 26 letters: A to Z.\nA for Apple, B for Ball, C for Cat.", "🔤 A B C", g_letter),
    C(1, "e1_words", "Picture Words", 1, "Look at the picture and say its name in English.", "🍎 Apple · 🐘 Elephant",
      mix((g_pic_word, 2), (g_missing, 1))),
    C(1, "e1_colours", "Colours (रंग)", 2, "Red, Blue, Green, Yellow, Black, White…", "🔴🔵🟢🟡", g_colour),
    C(1, "e1_animals", "Animals & Sounds", 2, "A dog barks. A cow moos. A lion roars.", "🐶🐄🦁", g_sound),
    C(1, "e1_numbers", "Number Words", 3, "1 one, 2 two, 3 three… 10 ten", "1️⃣ one", g_number_words),
    C(2, "e2_opposites", "Opposites", 1, "big ↔ small, hot ↔ cold, up ↔ down", "⬆️⬇️", g_opposite(False)),
    C(2, "e2_plural", "One and Many", 1, "cat → cats, box → boxes", "🐱 → 🐱🐱", g_plural(2)),
    C(2, "e2_rhyme", "Rhyming Words", 2, "cat – hat – bat – mat", "🎵", g_rhyme),
    C(2, "e2_words", "Spell the Word", 2, "Fill the missing letter.", "c _ t", mix((g_missing, 2), (g_pic_word, 1), (g_letter, 1))),
    C(2, "e2_a_an", "a / an", 3, "Use 'an' before vowel sounds: an apple, an egg.\nUse 'a' before others: a ball.", "an 🍎 · a ⚽", g_a_an),
    C(2, "e2_days", "Days & Months", 3, "7 days in a week, 12 months in a year.", "📅", g_days_months),
    C(3, "e3_plural", "Plurals (s / es / ies)", 1, "baby → babies, child → children", "👶 → 👶👶", g_plural(3)),
    C(3, "e3_gender", "Gender (He / She)", 1, "king → queen, boy → girl", "🤴👸", g_gender),
    C(3, "e3_isamare", "is / am / are", 2, "I am, He is, They are", "✍️", g_is_am_are),
    C(3, "e3_opposites", "Opposites", 2, "Find the opposite word.", "☀️🌙", g_opposite(False)),
    C(3, "e3_meaning", "Word Meanings (हिंदी ↔ English)", 2, "पानी = water, किताब = book", "📖", g_meaning),
    C(3, "e3_young", "Young Ones of Animals", 3, "Dog → Puppy, Cat → Kitten, Cow → Calf", "🐶→🐕", g_sound),
    C(4, "e4_past", "Past Tense Verbs", 1, "go → went, eat → ate, play → played", "⏪", g_past),
    C(4, "e4_synonyms", "Synonyms", 2, "big = large, fast = quick", "🟰", g_synonym),
    C(4, "e4_pronoun", "Pronouns", 2, "He, She, It, We, They are used in place of nouns.", "👦 → He", g_pronoun),
    C(4, "e4_collective", "Collective Nouns", 3, "a herd of cows, a flock of birds", "🐄🐄🐄", g_collective),
    C(4, "e4_spelling", "Correct Spelling", 3, "Choose the correctly spelt word.", "✅", g_spelling),
    C(4, "e4_articles", "Articles & is/am/are", 2, "a / an / the", "📝", mix((g_a_an, 1), (g_is_am_are, 1))),
    C(5, "e5_tenses", "Tenses", 1, "every day → present, yesterday → past, tomorrow → future", "⏰", g_tense(5)),
    C(5, "e5_degree", "Degrees of Comparison", 2, "tall → taller → tallest", "📏", g_compare),
    C(5, "e5_vocab", "Synonyms & Antonyms", 2, "Same meaning / opposite meaning", "🔁", mix((g_synonym, 1), (g_opposite(True), 1))),
    C(5, "e5_oneword", "One Word Substitution", 3, "A person who writes poems → poet", "✍️", g_oneword),
    C(5, "e5_spelling", "Spelling & Meanings", 3, "Spell it right!", "🔡", mix((g_spelling, 1), (g_meaning, 1))),
    C(6, "e6_tenses", "Tenses (All)", 1, "Present, Past, Future, Continuous, Perfect.", "⏳", g_tense(6)),
    C(6, "e6_pos", "Parts of Speech", 2, "Noun, Pronoun, Verb, Adjective, Adverb", "🧩", g_pos),
    C(6, "e6_vocab", "Vocabulary Builder", 2, "Synonyms, antonyms and one-word substitutes.", "📚",
      mix((g_synonym, 1), (g_opposite(True), 1), (g_oneword, 1))),
    C(6, "e6_grammar", "Grammar Mix", 3, "Plurals, gender, collective nouns, degrees.", "📐",
      mix((g_plural(3), 1), (g_gender, 1), (g_collective, 1), (g_compare, 1))),
    C(6, "e6_spelling", "Spelling Bee 🐝", 3, "Hard words, careful spelling.", "🐝", g_spelling),
]
