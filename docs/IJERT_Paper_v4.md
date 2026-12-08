# VidyaVoice v4: An Offline Raspberry Pi-Based Adaptive Voice Learning System with a Procedurally Generated 12-Lakh Question Bank for Primary Education in Rural India

[Your Name]¹, [Co-author]²
¹CSIR–National Physical Laboratory, New Delhi · ²[Institution]
[email@domain.com]

## Abstract

Rural primary education in India is constrained by unreliable internet connectivity: only 14.9% of rural households reported internet access in the NSS 75th Round. Widely used educational platforms assume a working connection and are therefore hard to use in such settings. This paper presents **VidyaVoice v4**, a fully offline, open-source learning system that runs on a Raspberry Pi 4 single-board computer (≈ ₹4,900). The Pi acts as a self-contained WiFi hotspot and web server; children use any Android phone browser.

The system makes four contributions:
1. A **procedurally generated SQLite question bank** of 12,47,841 unique multiple-choice questions over 219 chapters, 6 subjects and Classes 1–6. It is built entirely by algorithmic generators, without internet or external datasets.
2. A **history-aware adaptive selection engine**. It never repeats a question for a student until the chapter pool is exhausted, serves unseen questions first, shuffles answer options on every presentation, and weights question difficulty by the student's recent accuracy.
3. A **browser-based voice pipeline**. It matches spoken answers (Hindi, English, Hinglish, digits, option letters and ordinals) to options with a rule-based normaliser and Levenshtein fuzzy matching, and reads questions aloud with option-by-option highlighting.
4. A **teacher interface** for analytics, live question authoring and CSV import/export.

The evaluation is a reproducible technical evaluation, not a classroom trial:
- An automated suite of 102 checks validated all 12,47,841 stored questions (0 invalid, 0 duplicates).
- Correct-answer positions were uniform across A–D (χ² = 0.89 and 6.25 over 4,000 served questions; critical value 7.81 at p = 0.05).
- Option orders covered all 24 permutations, and 200 consecutive questions reached one student without a repeat.
- The answer-matching engine resolved 20/20 scripted test utterances correctly, including two must-reject cases.
- Under a load test with simulated children, a single CPU core served 600 concurrent students with zero errors (95th-percentile latency 0.60 s) using about 70 MB of memory.

The practical concurrency limit is the Pi's built-in WiFi radio: 7 phones with standard firmware and about 19 with the alternative "minimal" firmware. An ordinary access-point router extends this. A classroom pilot measuring speech-recognition accuracy and learning outcomes is planned.

**Keywords:** Offline EdTech, Raspberry Pi, Procedural Question Generation, Adaptive Learning, Voice User Interface, Hindi NLP, Rural India, Edge Computing, SQLite, Primary Education

## 1. Introduction

India's rural households remain poorly connected. The NSS 75th Round reported internet access in only 14.9% of rural households [1]. During COVID-19 school closures, UNICEF estimated that about 247 million children in India were affected [2]. Digital learning was unavailable to many of them for want of connectivity and devices.

Most educational platforms are built around a continuous internet connection, for video streaming, content synchronisation or progress tracking. In a school without reliable connectivity, these platforms cannot be used at all. India's National Education Policy 2020 calls for technology to reach every learner [15], which requires solutions that work offline.

VidyaVoice is designed from first principles to operate without internet. A Raspberry Pi 4 broadcasts its own WiFi network. Students connect with any Android phone and open the portal in Chrome:
- `http://10.42.0.1:5000` to answer by tapping
- `https://10.42.0.1:5443` to answer by voice, since browsers allow microphone access only on secure origins

No content is downloaded at run time, and the portal makes no network request beyond the Pi. This was verified automatically (Section 8.6).

Version 4 replaces the manually curated JSON question set of earlier versions (≈ 280 questions) with a procedurally generated SQLite question bank of 12,47,841 questions. One generator module per subject produces well-formed multiple-choice questions through deterministic mathematical and template-based procedures. The bank covers 6 subjects (Mathematics, Science/EVS, Hindi, English, Reasoning, Activity & GK) and Classes 1–6.

### 1.1 Research Questions

- **RQ1:** Can procedural generation produce a large (10+ lakh), valid multiple-choice question bank for the Indian primary curriculum without internet or external datasets?
- **RQ2:** Can a selection engine guarantee non-repetition, unbiased answer positions and per-presentation option shuffling at this scale on low-cost hardware?
- **RQ3:** Can a rule-based matcher map the transcripts of spoken Hindi/English/Hinglish answers to the correct option, including numbers, option letters and ordinals?
- **RQ4:** How many students can use one Raspberry Pi 4 deployment simultaneously, and what limits it?

### 1.2 Contributions

1. A procedural question generation framework: 6 subject generators, 199 generated chapters plus 20 chapters carried over from v3, and 12.47 lakh validated questions, in pure Python.
2. A history-aware selection engine with unseen-first pool cycling, difficulty weighting and runtime option shuffling, with statistical tests of its randomness.
3. An offline-first voice interface: rule-based answer matching for numbers, words, letters and ordinals, plus read-aloud with option highlighting.
4. An open-source deployment on Raspberry Pi 4, with teacher tooling, an automated 102-check test suite and a reproducible load-testing tool.

## 2. Related Work

### 2.1 Offline Educational Technology

Kolibri [3] distributes educational content from local servers in low-connectivity settings, including downloaded open courseware. RACHEL [4] similarly serves cached content offline. These systems focus on content distribution; their question banks are fixed, so the same items repeat for every learner. The Raspberry Pi Foundation documents the platform's suitability for schools [5]. VidyaVoice targets interactive, voice-enabled practice with a non-repeating, procedurally generated bank.

### 2.2 Automatic Question Generation

Heilman and Smith [6] ranked automatically generated questions from text, and SQuAD [7] enabled neural question-generation models. Kurdi et al. [8] systematically review automatic question generation for education and note that most systems generate from text or ontologies. Neural approaches need GPUs or large models, which do not fit a Raspberry Pi. VidyaVoice instead uses **parameterised generation**: question parameters (numbers, operations, items, facts) are drawn by algorithms, and answers and distractors are computed. This follows the intelligent-tutoring tradition of parameterised problems [9], [10], adapted to offline, low-resource deployment.

### 2.3 Adaptive Learning Systems

Knowledge tracing [11] underpins many intelligent tutoring systems. Adaptive instruction usually assumes a persistent server for student modelling [12]. VidyaVoice keeps a lightweight student model (answer history and recent accuracy) in a local SQLite database on the Pi, so no external connectivity is needed.

### 2.4 Hindi Speech Recognition

Hindi ASR accuracy varies widely with accent and dialect. The LAHAJA benchmark [13] shows substantial differences across Hindi accents. Edit-distance matching is an established way to tolerate transcription noise in automated short-answer grading [14]. VidyaVoice does not train an acoustic model. It uses the browser's speech recognition and adds a bounded-vocabulary matcher, which only needs to choose among four known options.

### 2.5 Research Gap

We found no prior system that combines all of the following:
1. Fully offline operation.
2. A lakh-scale, procedurally generated question bank.
3. Per-student non-repeating adaptive selection.
4. Voice interaction in Hindi and English for primary school children.
5. Hardware costing about ₹5,000.

## 3. System Architecture

![System architecture of VidyaVoice v4](figures/fig1_architecture.png)

### 3.1 Hardware

VidyaVoice v4 runs on a Raspberry Pi 4 Model B (2 GB RAM or more) with a 32 GB microSD card (A1/A2 class recommended). The measured server process uses about 70 MB of resident memory, and 73 MB at peak during a 400-student load test (Section 8.5). The question bank file is 593 MB and is read through the operating system's page cache.

| Component | Specification | Cost (INR) |
|---|---|---|
| Raspberry Pi 4 Model B | 2 GB RAM, quad-core Cortex-A72 | ₹4,000 |
| microSD card | 32 GB, A1/A2 (bank ≈ 600 MB) | ₹400 |
| USB-C power adapter | 5 V / 3 A | ₹500 |
| **Total** | | **₹4,900** |

Table: Hardware bill of materials

### 3.2 Network Configuration

On Raspberry Pi OS Bookworm, setup creates a NetworkManager access-point connection in "shared" mode. On the older Bullseye release, it uses `hostapd` with `dnsmasq`. Either way, the Pi broadcasts the WPA2 network "VidyaVoice-School" at `10.42.0.1/24` and serves addresses to the phones.

The Pi 4's on-board WiFi chip limits the number of associated phones in access-point mode: 7 with the standard firmware and about 19 with the alternative "minimal" firmware [19], [20]. The setup script selects the minimal firmware automatically. For larger classes, a helper script (`tools/router_mode.sh`) puts an ordinary WiFi router in access-point mode on the Pi's Ethernet port, and the Pi serves `10.43.0.0/24` there.

One Python process runs two servers:
- **HTTP on port 5000**, served by Waitress with 12 worker threads, for tap-based use.
- **HTTPS on port 5443**, served by Werkzeug's threaded server with a self-signed certificate created locally by `openssl` (`tools/make_cert.sh`). Chrome exposes speech recognition only in secure contexts, so voice answers use this port. Each phone accepts the certificate warning once.

### 3.3 Software Stack

| Layer | Technology | Rationale |
|---|---|---|
| Web framework | Python Flask (3.1 tested; ≥ 2.2) | Small, no build step |
| HTTP server | Waitress | Multi-threaded, pure Python |
| Databases | SQLite 3, WAL mode | Embedded, zero configuration |
| Frontend | HTML5, CSS3, vanilla JavaScript | Runs in any phone browser |
| Font | Baloo 2 (bundled WOFF2, SIL OFL) | Hindi + Latin, no CDN |
| Voice input | Web Speech API (hi-IN / en-IN) | Browser-native |
| Voice output | SpeechSynthesis API | Browser-native |

Table: Software stack

Student data (`vidyavoice.db`: students, progress, seen history, answers) is kept separate from content (`question_bank.db`: subjects, chapters, questions). The bank can therefore be rebuilt or extended without touching student records. Normal quiz traffic only reads the bank; only teacher actions (adding, importing or hiding questions) write to it.

## 4. Procedural Question Generation

### 4.1 Overview

The generation subsystem has these parts:
- Six subject modules (`maths.py`, `science.py`, `hindi.py`, `english.py`, `reasoning.py`, `activity.py`).
- A shared utility module (`common.py`).
- A database access layer (`database/qbank.py`).
- A build script (`build_question_bank.py`).

Each of the 199 generated chapters binds a class, subject, title, short lesson text and a generator function. The 20 additional chapters hold the 177 hand-written v3 questions, mapped to the classes they suit.

| Subject | Chapters | Questions |
|---|---|---|
| गणित (Maths) | 54 | 6,16,231 |
| तर्कशक्ति (Reasoning) | 31 | 2,22,487 |
| हिंदी (Hindi) | 32 | 1,84,223 |
| English | 37 | 1,25,395 |
| विज्ञान / EVS (Science) | 36 | 63,077 |
| गतिविधि / GK (Activity & GK) | 29 | 36,428 |
| **Total** | **219** | **12,47,841** |

Table: Question bank of the default v4 build (20,000 per chapter cap)

The class distribution is 1,29,197 (Class 1), 1,83,683 (2), 1,61,656 (3), 2,54,414 (4), 2,35,756 (5) and 2,83,135 (6). By difficulty level, there are 3,01,617 easy, 4,51,006 medium and 4,95,218 hard questions.

### 4.2 Generator Design Pattern

A generator is a function that receives a random-number generator `rng` and returns a dictionary with the following fields:
- `q`: the question text
- `options`: four strings
- `answer`: the index of the correct option
- `hint`
- `spoken_q`
- `difficulty`: 1 to 3
- `uniq`: the de-duplication key

The helper `mcq()` builds this structure. It takes the correct value and a pool of distractors, keeps three distinct distractors, shuffles the four options and records the index of the correct one. It rejects the question if fewer than three distinct distractors exist.

For arithmetic, `near_numbers()` proposes plausible distractors: ±1, ±2, ±10, a magnitude-scaled offset and the digit reversal of the answer. A weighted mixer `mix()` combines several question types within one chapter. Generators are seeded, so a build is reproducible.

### 4.3 Mathematics Generator

Mathematics questions are correct by construction because the answer is computed. A simplified excerpt from the addition generator is shown below.

```python
def g_add(lo, hi, words=True, terms=2):
  def g(rng):
    nums = [rng.randint(lo, hi)
            for _ in range(terms)]
    s = sum(nums)
    d = diff_of(s, hi * 0.6, hi * 1.3)
    if words and terms == 2 \
            and rng.random() < 0.35:
      # word problem, e.g. "रवि के पास 5 सेब
      # थे। उसे 3 सेब और मिले। अब कुल कितने?"
      ...
    q = " + ".join(map(str, nums)) + " = ?"
    return mcq(q, s, near_numbers(s, rng),
               diff=d, rng=rng)
  return g
```

The other maths generators cover counting with pictures, place value, the four operations, money, measurement, time and calendar, fractions, decimals, percentages, factors, HCF/LCM, geometry, integers, simple algebra, ratio and speed. Large numbers use the Indian grouping style (e.g. 1,23,456).

The other subjects combine curated fact banks with templates. The banks cover synonyms, antonyms, gender and number in Hindi, plurals and tenses in English, organs and nutrients in Science, and capitals and national symbols in GK. Reasoning uses procedural number and letter series, coding–decoding, direction and ranking puzzles.

### 4.4 De-duplication

Each question's `uniq` key is normalised (whitespace collapsed, lower-cased) and hashed with SHA-1. The first 20 hexadecimal characters (80 bits) are kept. The `uniq` key is the question text, or the text plus the option set for "which of these" items. The schema enforces `UNIQUE(chapter_id, qhash)`, and inserts use `INSERT OR IGNORE`, so re-running the builder only adds new questions.

With at most 20,000 questions per chapter, the birthday-bound collision probability per chapter is about 2×10⁻¹⁶, which is negligible.

### 4.5 Saturation and Scalability

The builder has two parameters: `--per-chapter` (the target count) and `--max-size-gb` (a safety limit). A chapter stops early after 600 consecutive duplicate draws, which shows that its generator's space is exhausted.

In the default build, 50 chapters reach the 20,000 cap. These are mainly numerical maths, reasoning and calendar chapters. Fact-based chapters saturate at their natural size, as low as 10 distinct items. This is why Science/EVS and GK hold fewer questions than Mathematics (Table III). Teachers can enlarge these chapters with their own questions.

The default build took 124 s on a 2-vCPU cloud VM and produced 593 MB. On a Pi 4, we estimate 15–20 minutes; this estimate has not been measured. If the bank is missing when the server starts, the builder runs once before the server begins serving.

## 5. Question Selection

### 5.1 Selection Algorithm

Selection is implemented in `database/qbank.py`.

**History.** For each student, a `seen` table records every question shown, keyed by (student, chapter, question). Candidate questions exclude ones already seen.

**Unseen-first pool cycling.** If a quiz needs more questions than remain unseen, all remaining unseen questions are taken first. The rest are topped up from already-seen ones, never duplicating a question within a quiz. When a student has seen every question in a chapter, that chapter's history is cleared and a new random cycle starts.

**Difficulty weighting.** Recent accuracy is computed over the student's last 40 answered questions, and only once at least 8 answers exist. It selects a set of weights for difficulty levels 1, 2 and 3:

| Recent accuracy | Weight easy | Weight medium | Weight hard |
|---|---|---|---|
| No history (< 8 answers) | 1.0 | 1.0 | 0.8 |
| ≥ 85% | 0.5 | 1.0 | 1.6 |
| 50–85% | 1.0 | 1.2 | 1.0 |
| < 50% | 1.6 | 1.0 | 0.4 |

Table: Difficulty weights

For chapters with up to 3,000 questions, candidates are ordered by the Efraimidis–Spirakis key `u^(1/w)` [16], where `u` is uniform on [0,1). This gives a weighted random order without replacement.

**Large chapters.** For chapters with more than 3,000 questions, the engine probes random IDs between the chapter's minimum and maximum ID through the `(chapter_id, id)` B-tree index. This reads O(log n) index pages per probe instead of scanning the chapter. A probed question is accepted with probability w/1.6, which applies the same difficulty preference.

**Mixed tests.** A test spreads the required number of questions over all chapters of the subject (or of all subjects) in a shuffled round-robin. The final question order is shuffled again.

### 5.2 Option Shuffling

Options are shuffled every time a question is presented, not only when it is generated:

```python
opts = json.loads(r["options_json"])
order = list(range(len(opts)))
rng.shuffle(order)  # random.SystemRandom()
options = [opts[j] for j in order]
answer = order.index(r["answer"])
```

The same question therefore appears with a different A/B/C/D arrangement each time and to each student. The correct-answer position is unbiased (Section 8.3).

## 6. Voice Interface

### 6.1 Pipeline

The voice subsystem (`static/js/voice.js`) runs entirely in the phone's browser and has three stages:
1. **Speech recognition.** The Web Speech API runs with `maxAlternatives = 8`. The language is `hi-IN`, or `en-IN` when the options are in English.
2. **Answer matching.** All 8 alternative transcripts, plus any numbers extracted from them, are scored against all 4 options.
3. **Speech output.** The SpeechSynthesis API reads the question and options.

### 6.2 Normalisation

Before matching, transcripts and options are normalised:
- Emoji and punctuation are removed and the text is lower-cased.
- Devanagari digits (०–९) become ASCII digits.
- The nukta is removed (ज़ → ज) and chandrabindu becomes anusvara.
- Each option is expanded into alternative forms, so "दिल (हृदय)" also yields "दिल" and "हृदय", and "100 / 112" yields "100" and "112".

Number words in Hindi (Devanagari and Roman) and English are converted to integers, including compounds with सौ/hundred and हज़ार/thousand.

### 6.3 Hierarchical Scoring

Each pair of (transcript, option form) receives a score from 0 to 100:

| Rule | Score |
|---|---|
| Exact normalised match; or numbers match and the option is purely numeric | 100 |
| Both are members of the same equivalence group (e.g. red/लाल) | 95 |
| All numbers of a mixed option match (e.g. "2 घंटे 45 मिनट") | 92 |
| Spoken option letter / ordinal ("बी", "option C", "तीसरा") | 90* |
| Both contain a member of one equivalence group | 85 |
| Spoken text contains the option / option contains spoken text | 80 / 75 |
| Levenshtein distance d ≤ 1–3 (by option length) | 72 − 8d |
| Some (not all) numbers of the option match | 60–80 |
| Word-level fuzzy match (≥ 65% of option words) | 62 |

Table: Answer-matching scores

\* A letter or ordinal is accepted only if no option text scored 95 or more. Without this rule, a Hindi vowel option such as "ए" would be mistaken for "option A".

The best-scoring option is selected only if it scores at least 60. Otherwise the interface asks the child to repeat or tap.

### 6.4 Read-Aloud with Highlighting

The question and each option are spoken as separate utterances. As each utterance starts, the corresponding element (the question or option A–D) is highlighted on screen. Children can follow along even before they read fluently.

A preprocessing step makes mathematical text speakable. For example, "7 × 5 = ?" is read as "7 गुणा 5 बराबर कितना?", and ÷, °C and analogy notation (a : b :: c : ?) are handled too.

A Hindi voice is preferred for Hindi text and an Indian-English voice for English text. Speech rate is 0.9× the child's chosen speed (slow, normal or fast), and pitch is 1.08. A speaker button replays the question, and hints and results are also spoken.

### 6.5 Inputs

Children can answer in four ways: by speaking the answer, by speaking the option letter or ordinal, by tapping, or on a keyboard (keys 1–4 or A–D, with Space for the microphone).

When speech recognition is unavailable, the interface explains why and points to the HTTPS page. This happens on plain HTTP pages or in browsers without the API. Tapping always remains available.

## 7. Teacher Interface

The teacher panel is protected by a PIN that the server checks (`VV_TEACHER_PIN`). It provides:
- An overview: number of students, attempts, average stars, subject-wise average scores and recent activity.
- A question-bank browser with per-class and per-subject counts, search and filters, and a soft "hide" for unwanted questions.
- A form to add a question, with a live preview of how children will see it.
- CSV import (with a template), and CSV export.

Teacher questions are stored with `source = 'teacher'` (or `'csv'`) and are never changed by the builder. Command-line equivalents are `tools/import_csv.py` and `tools/export_csv.py`. By default the export covers teacher and CSV questions; `--all` exports the full bank.

## 8. Technical Evaluation

### 8.1 Method

This evaluation is reproducible with the open-source test suite (`tests/run_tests.py`) and load tester (`tools/load_test.py`). It covers the software system. A classroom study with children is future work (Section 10).

The automated suite has 102 checks in seven phases: generators, database integrity, randomness, HTTP API, voice matching, browser end-to-end tests, and speed. All 102 checks passed, both on the development copy and on a fresh install from the release archive.

Measurements were taken on a 2-vCPU cloud VM with Python 3.11 and SQLite. For load tests, the server process was pinned to a single core.

![Student screens: home, quiz with voice panel, feedback, result](figures/fig2_screens.png)

### 8.2 Question Bank Validity

- **Generators:** 59,159 questions generated across all 199 chapters (300 draws each) were valid: four distinct non-empty options and a correct-answer index of 0–3. No generator raised an error.
- **Stored bank:** a full scan found all 12,47,841 stored questions valid, no duplicates within any chapter, and correct per-chapter counts.
- **Coverage:** every class from 1 to 6 has all six subjects, and every class has a time-and-calendar activity chapter.

### 8.3 Randomness and Non-Repetition

| Property | Result |
|---|---|
| Correct-answer position over 4,000 served questions | A 25.5%, B 24.7%, C 25.2%, D 24.6% (χ² = 0.89); repeat run χ² = 6.25 (critical 7.81, p = 0.05) |
| Option orders for one question in 300 presentations | 24 of 24 permutations |
| Shuffled answer still marks the right option | 50 of 50 |
| Consecutive questions to one student (one chapter) | 200 of 200 unique |
| Overlap between two students' quizzes | 0 of 10 |
| 44-question chapter | All seen in 5 quizzes, then a new cycle |
| Subject of first question in mixed tests (120 tests) | All 6 subjects occur |

Table: Randomness tests

The unseen-first rule was added after this test suite found that the first version could occasionally repeat a question within a pool cycle.

### 8.4 Answer-Matching Engine

The matcher was tested on 20 scripted transcripts with their option sets, chosen to cover each rule:
- Hindi and English number words ("सात" → 7, "twelve" → 12).
- Letters and ordinals ("बी", "ऑप्शन सी", "option D", "तीसरा", "पहला वाला").
- Parenthesised and emoji options ("दिल" → "दिल (हृदय)", "मोर" → "मोर 🦚").
- Nukta variants ("सफेद" → "सफ़ेद").
- Mixed numbers ("दो घंटे पैंतालीस मिनट" → "2 घंटे 45 मिनट", not "2 घंटे 55 मिनट").
- A vowel option "ए" that must not be read as "A".
- Two inputs that must be rejected.

All 20 were resolved correctly, and 5 of 5 speech normalisations produced the expected text.

These tests measure the matching logic on given transcripts. They do not measure speech recognition accuracy with children's voices, which depends on the device's recogniser and is part of the planned pilot.

### 8.5 Performance and Concurrency

Selecting a 10-question quiz from a 20,000-question chapter took 6.7–7.9 ms on average. A 20-question mixed test drawn from all 38 chapters of Class 6 took 73–77 ms.

The load tester simulates children. Each one loads the page (HTML, CSS, JavaScript and font), logs in, opens a subject and takes a 10-question quiz, or 1 time in 5 a 20-question test. It thinks 6 s per question, then submits and views home and the leaderboard. All simulated children start within the first 5 seconds.

| Simulated students | Requests/s | p50 | p95 | p99 | Errors |
|---|---|---|---|---|---|
| 100 | 20 | 1 ms | 10 ms | 30 ms | 0 |
| 200 | 41 | 2 ms | 29 ms | 107 ms | 0 |
| 400 | 81 | 123 ms | 308 ms | 532 ms | 0 |
| 600 | 121 | 298 ms | 600 ms | 755 ms | 0 |

Table: Load test (single CPU core, realistic pacing)

In a stress run at 12× normal pacing, throughput peaked at about 450 requests per second (p95 1.5 s, still with zero errors). One child generates about 0.2 requests per second. Server memory stayed at 70–73 MB.

The first version of the load test exposed a deployment bug. Waitress allows 100 open connections by default, and a phone browser keeps up to six, so new students waited up to 57 s for their first page once more than about 17 phones were connected. Raising the connection limit to 3,000 [18], switching to `poll()` and setting `LimitNOFILE=8192` in the systemd unit removed the problem (Table VII shows the results after the fix).

A Raspberry Pi 4 core runs Python roughly 4–6× slower than the VM core used here. That suggests 75–110 requests/s, or roughly 350–500 active children, as the server-side ceiling. This is an estimate, and the load tester is provided so it can be measured on site. In practice, the WiFi radio is the binding constraint: 7 or about 19 phones on the built-in hotspot (Section 3.2).

### 8.6 Offline Operation

During the browser end-to-end test, every network request made by the page was recorded. No request left the Pi: fonts, scripts and styles are all served locally, and the page produced no JavaScript errors.

Two dependencies remain:
- **Speech synthesis** uses the phone's installed voices, which work offline on most Android phones.
- **Speech recognition** in Chrome on Android may route audio to an online service unless the offline speech pack for the language is installed. This is discussed in Section 9.5.

## 9. Discussion

### 9.1 RQ1: Procedural Generation

The bank of 12,47,841 valid questions, built in about two minutes on commodity hardware without internet or models, shows that parameterised generation can supply a large primary-level bank.

Mathematics, reasoning and calendar work are algorithmic by nature and scale almost without limit. Fact-based subjects are bounded by the curated fact banks. This shows up as uneven subject sizes (Table III) and is the main place where teacher-contributed questions add value.

### 9.2 RQ2: Selection Engine

The statistical checks confirm the following:
- There is no positional bias.
- Option orders cover all permutations.
- Students do not see repeats until a pool is exhausted.
- Students see different questions from each other.

The unseen-first rule was added because the test suite found a case that broke non-repetition. This shows the value of automated randomness tests.

The difficulty weighting is implemented as specified (Table IV). We have not yet measured its effect on learning.

### 9.3 RQ3: Answer Matching

The matcher handles the forms children are likely to use (numbers, option names, letters and ordinals) and avoids known traps such as the vowel "ए". Its end-to-end accuracy with real children depends on the recogniser's transcripts. It is therefore an open question for the pilot study, where we will measure accuracy per answer type against teacher-recorded intended answers.

### 9.4 RQ4: Deployment Viability

The server is not the bottleneck. One CPU core sustained 600 simulated children with sub-second 95th-percentile latency and about 70 MB of memory. The deployment limit is the Pi's built-in WiFi: about 19 phones with the minimal firmware, or more with an inexpensive access-point router.

At ₹4,900 per Pi and 19 phones on the built-in radio, the hardware cost is about ₹258 per concurrently connected student. This excludes the phones, which the system assumes already exist. Installation is a single script (`sudo ./setup_rpi.sh`).

### 9.5 Limitations

- **No classroom data yet.** The evaluation is technical. Learning outcomes, engagement and speech-recognition accuracy with children have not been measured.
- **Speech recognition may need internet.** Chrome on Android may use an online recogniser for `hi-IN` unless the offline language pack is installed. This partly contradicts the offline design goal, although tapping and listening work fully offline.
- **Raspberry Pi performance is estimated.** It is extrapolated from VM measurements. The included load tester should be run on the target hardware.
- **Fact-based chapters are small.** Some contain only tens of distinct questions and repeat sooner.

## 10. Future Work

1. **Classroom pilot.** A study in Classes 1–6 measuring:
   - speech-recognition accuracy per answer type against teacher-recorded intended answers;
   - quiz completion and time on task, compared with tap-only use;
   - pre/post learning gains, with a control group to isolate the effect of adaptivity.
2. **Fully offline speech recognition.** A small on-device recogniser (e.g. Vosk or Whisper-tiny) on the Pi or the phone, to remove the dependency on the browser's recogniser.
3. **Larger fact banks and regional languages.** Expanding the Science/GK templates and adding generators for Marathi, Bengali, Tamil and Telugu. Only templates and equivalence tables need localising, and open Indic NLP resources [17] can help build them.
4. **Solar operation.** A small panel and battery pack for schools without reliable grid power.

## 11. Conclusion

VidyaVoice v4 shows that an offline Raspberry Pi 4 (≈ ₹4,900) can serve a classroom with a voice-enabled practice portal backed by 12.47 lakh procedurally generated, validated questions.

Automated tests confirm the system's key properties:
- Every stored question is valid.
- Answer positions are unbiased and options are re-shuffled on every presentation.
- Questions do not repeat for a student until the pool is exhausted.
- The answer matcher handles numbers, words, letters and ordinals in Hindi and English.

Load tests show that the software can serve hundreds of simultaneous students. The practical limit is the Pi's built-in WiFi radio, which an inexpensive router lifts. The source code, generators, test suite and load tester are open source to support replication and the planned classroom evaluation.

## References

[1] NSO, "Key Indicators of Household Social Consumption on Education in India, NSS 75th Round (July 2017–June 2018)," Ministry of Statistics and Programme Implementation, Government of India, 2019.

[2] UNICEF, "COVID-19 and school closures: one year of education disruption," UNICEF, 2021.

[3] Learning Equality, "Kolibri: the offline app for universal education," Learning Equality, 2022.

[4] World Possible, "RACHEL: Remote Area Community Hotspot for Education and Learning," World Possible, 2020.

[5] Raspberry Pi Foundation, "Raspberry Pi for education," Raspberry Pi Foundation, Cambridge, UK, 2023.

[6] M. Heilman and N. A. Smith, "Good question! Statistical ranking for question generation," in Proc. NAACL-HLT, Los Angeles, 2010, pp. 609–617.

[7] P. Rajpurkar, J. Zhang, K. Lopyrev and P. Liang, "SQuAD: 100,000+ questions for machine comprehension of text," in Proc. EMNLP, Austin, 2016, pp. 2383–2392.

[8] G. Kurdi, J. Leo, B. Parsia, U. Sattler and S. Al-Emari, "A systematic review of automatic question generation for educational purposes," International Journal of Artificial Intelligence in Education, vol. 30, no. 1, pp. 121–204, 2020.

[9] K. VanLehn, "The relative effectiveness of human tutoring, intelligent tutoring systems, and other tutoring systems," Educational Psychologist, vol. 46, no. 4, pp. 197–221, 2011.

[10] S. Ritter, J. R. Anderson, K. R. Koedinger and A. Corbett, "Cognitive Tutor: Applied research in mathematics education," Psychonomic Bulletin & Review, vol. 14, no. 2, pp. 249–255, 2007.

[11] A. T. Corbett and J. R. Anderson, "Knowledge tracing: Modeling the acquisition of procedural knowledge," User Modeling and User-Adapted Interaction, vol. 4, no. 4, pp. 253–278, 1994.

[12] V. Aleven, E. A. McLaughlin, R. A. Glenn and K. R. Koedinger, "Instruction based on adaptive learning technologies," in Handbook of Research on Learning and Instruction, 2nd ed., R. E. Mayer and P. A. Alexander, Eds. Routledge, 2017, pp. 522–560.

[13] T. Javed et al., "LAHAJA: A robust multi-accent benchmark for evaluating Hindi ASR systems," in Proc. Interspeech, 2024.

[14] S. Burrows, I. Gurevych and B. Stein, "The eras and trends of automatic short answer grading," International Journal of Artificial Intelligence in Education, vol. 25, no. 1, pp. 60–117, 2015.

[15] Ministry of Education, "National Education Policy 2020," Government of India, 2020.

[16] P. S. Efraimidis and P. G. Spirakis, "Weighted random sampling with a reservoir," Information Processing Letters, vol. 97, no. 5, pp. 181–185, 2006.

[17] D. Kakwani et al., "IndicNLPSuite: Monolingual corpora, evaluation benchmarks and pre-trained multilingual language models for Indian languages," in Findings of EMNLP, 2020, pp. 4948–4961.

[18] Waitress documentation, "Arguments to waitress.serve: connection_limit, asyncore_use_poll," Pylons Project, 2024.

[19] RaspAP, "Frequently asked questions: maximum number of clients," RaspAP documentation, 2024. https://docs.raspap.com/faq/

[20] Home Assistant OS, "Max 7 Wi-Fi stations are supported in Access Point mode on Raspberry Pi 4," GitHub issue #3502, 2024.
