# 🎙️ VidyaVoice v4 — बोलो · सुनो · सीखो (100% Offline, Raspberry Pi)

Offline voice-learning portal for rural schools. It runs on a Raspberry Pi 4 and makes its own WiFi.
Children open it on any phone or tablet — **no internet needed**.

![Home](docs/screenshots/02_home.png)

## ✨ What's new in v4
| | Feature |
|---|---|
| 🎨 | **Brand-new kid-friendly UI**: colourful subject cards, big 3D buttons, avatars, stars, daily goal ring, 🔥 day streak, confetti and sounds. Works on phones, tablets and desktops. |
| 🔤 | **Offline font** (Baloo 2, Hindi + English) is bundled, so nothing is downloaded from the internet. |
| 🎤 | **Voice answer**: tap the mic and say the answer, the letter ("A", "बी", "option C") or the position ("पहला", "तीसरा"). |
| 👆 | **Tap answer**: big A/B/C/D option buttons. The keyboard also works (1–4 / A–D, Space = mic). |
| 🔊 | **Listen**: the question and all 4 options are read aloud, with each one highlighted as it is read. You can also hear the lesson, the hints and the result. Hindi or English voice is picked automatically. |
| 📚 | **12+ lakh questions** (1,247,841 in the default build) for Class 1–6 across 6 subjects, with a ⏰ Time Activity chapter in every class. |
| 🔀 | **Random every time**: new questions each quiz, never repeated for a student, and the 4 options are placed in a random order (A/B/C/D) for every student, every time. |
| ⏱️ | **Timed tests**: per subject or 🏆 Mega Test. You choose 10–50 questions and 5–30 minutes. Answers are shown at the end. |
| 📋 | **Result screen**: score ring, stars, time taken, and a review of every answer. |
| 🏆 | **Leaderboard** with a podium, for your class or all classes. |
| 👩‍🏫 | **Teacher panel** (PIN keypad): overview, question-bank browser, add a question with a live preview, CSV import and export. |
| 🔐 | **Optional HTTPS voice page** (`https://10.42.0.1:5443`). Phone browsers only allow the microphone on https pages. |
| 🧪 | **Automatic test suite** with 100+ checks, plus a screenshot generator. |

## 🚀 New installation (Raspberry Pi 4)
```bash
cd ~ && unzip VidyaVoice_v4.zip && cd vidyavoice_rpi
chmod +x setup_rpi.sh && sudo ./setup_rpi.sh     # internet needed only during this step
sudo reboot
```
Setup takes about 20–30 minutes on a Pi 4, mostly to build the 12 lakh question bank. After reboot:

| | |
|---|---|
| 📡 WiFi | **VidyaVoice-School** / password **vidyavoice123** |
| 🌐 Students (tap answers) | **http://10.42.0.1:5000** |
| 🎤 Students (voice answers) | **https://10.42.0.1:5443** — the first time, tap *Advanced → Proceed* |
| 👩‍🏫 Teacher PIN | **1234** (change it with `VV_TEACHER_PIN` in `/etc/systemd/system/vidyavoice.service`) |

## ⬆️ Upgrade from v3 (keeps all student data)
```bash
cd ~
mv vidyavoice_rpi/data ~/vv_data_backup          # 1. keep your data
rm -rf vidyavoice_rpi
unzip -o VidyaVoice_v4.zip                        # 2. new files
mv ~/vv_data_backup/* vidyavoice_rpi/data/ && rmdir ~/vv_data_backup
cd vidyavoice_rpi && sudo bash upgrade_to_v4.sh   # 3. grows the bank to 12 lakh, makes the voice certificate, restarts
```
Your hotspot settings are not changed. After the upgrade, open `http://10.42.0.1:5000` on a phone. If the phone still shows the old page, refresh it once.

## 👨‍👩‍👧‍👦 How many students at once?
| Setup | Phones at the same time |
|---|---|
| Pi built-in hotspot, standard WiFi firmware | 7 |
| Pi built-in hotspot, **minimal firmware** (setup/upgrade switches it automatically) | **≈ 19** |
| Pi + any WiFi router in Access Point mode: `sudo bash tools/router_mode.sh` → http://10.43.0.1:5000 | **≈ 50–100+** |

The server itself handled **600 simulated children on one CPU core** with 0 errors (p95 0.6 s). The WiFi is the limit, not the software. Full results are in `docs/CAPACITY.md`. Measure your own Pi with `python3 tools/load_test.py --students 20 50 100`.

## 💻 Try it on a laptop
```bash
pip install flask
python3 app.py            # the first run builds the question bank (a few minutes)
# open http://localhost:5000
```

## 📚 Question bank (SQLite, open source)
| Build | Questions | Size | Time (Pi 4) |
|---|---|---|---|
| `--per-chapter 3000` (v3 default) | ≈ 2.8 lakh | ≈ 135 MB | ≈ 3 min |
| `--per-chapter 20000` (**v4 default**) | **≈ 12.5 lakh** | ≈ 600 MB | ≈ 15–20 min |
| `--per-chapter 100000` | 40+ lakh | ≈ 2–3 GB | ≈ 1–2 h |
| `--per-chapter 0` (maximum) | until each chapter runs out of new questions | up to your limit | hours |

```bash
python3 build_question_bank.py --per-chapter 100000 --max-size-gb 14   # bigger, with a safe stop at 14 GB
python3 tools/db_stats.py                                              # counts per class and subject
```
Running the builder again only adds new unique questions. Teacher and CSV questions are never touched.
- Maths, reasoning and time chapters can grow almost without limit.
- Fact chapters (GK, science facts, vocabulary) are limited by the facts written in `generators/*.py`. Teachers can add more with the form or a CSV file.

**Randomness (tested):** the correct answer is at A/B/C/D about 25% each (χ² test). The same question shows all 24 possible option orders. A student gets 200 questions in a row with no repeat, and two students get different questions.

## 🎤 Voice: how it works
- **Listening (TTS)** uses the phone's own voice and works offline on most Android phones. Install *Google Text-to-Speech* with the Hindi voice pack for the best Hindi.
- **Speaking answers (speech recognition)** needs two things:
  1. The **https page** (`https://10.42.0.1:5443`), because browsers block the microphone on plain http pages.
  2. On Android, the phone's speech recognition. Many phones need internet for this, unless the *offline speech* language pack is downloaded (Settings → Google → Voice → Offline speech recognition → Hindi + English (India)).
- If the mic is not available, the app says so kindly and children simply **tap** the answers. Everything else keeps working.

## 👩‍🏫 Adding your own questions
- **Teacher → ➕ सवाल जोड़ो**: fill in the question, 4 options, the answer and a hint. A live preview shows how children will see it.
- **Teacher → 📥 CSV Import**, or `python3 tools/import_csv.py file.csv`:
```
class,subject,chapter,question,option_a,option_b,option_c,option_d,answer,hint,difficulty,spoken_q
3,maths,Teacher Maths,7 + 5 = ?,11,12,13,10,B,7 उँगलियाँ + 5,1,
```
- `subject`: maths / science / evs / hindi / english / reasoning / activity / gk
- `answer`: A–D, 1–4, or the exact text of the correct option
- In Excel, save as **CSV UTF-8** so Hindi text is kept.

## 🧪 Tests & screenshots
```bash
python3 tests/run_tests.py --quick     # all phases (about 1 min); without --quick it scans every stored question
python3 tests/seed_demo.py             # optional: demo students for a classroom demo
python3 tests/screenshots.py           # screenshots of every screen → docs/screenshots/
```
The test phases are: generators, database integrity, randomness, API, voice matching, a full browser UI test (with an offline check that nothing leaves the Pi), and speed. Results are written to `docs/TEST_REPORT.md`.
The UI phase and the screenshots need Playwright (`pip install playwright && python3 -m playwright install chromium`, one time, internet needed). If Playwright is missing, those checks are skipped.

## 🗂️ Folder structure
```
app.py                     Flask server (student + teacher API, optional HTTPS voice server)
templates/index.html       Page layout (all screens)
static/css/app.css         Design (colours, buttons, animations)
static/js/app.js           Screens, quiz, tests, leaderboard, teacher panel
static/js/voice.js         Voice engine: answer matching, read-aloud with highlight
static/fonts/              Baloo 2 font (SIL Open Font License), offline
build_question_bank.py     Builds / grows data/question_bank.db
generators/                Question generators (maths, science, hindi, english, reasoning, activity)
database/                  SQLite schema + random question picker
tools/                     CSV import/export, db_stats, make_cert.sh, check_network.sh, fix_hotspot.sh
tests/                     run_tests.py, screenshots.py, seed_demo.py
docs/screenshots/          Demo screenshots (phone + desktop)
setup_rpi.sh / upgrade_to_v4.sh
```

## ❗ Troubleshooting
| Problem | Fix |
|---|---|
| Phone can't open http://10.42.0.1:5000 | Turn mobile data **OFF**. When the phone says "No internet", choose **Stay connected**. Then run `bash tools/check_network.sh` on the Pi. |
| Hotspot missing | `sudo bash tools/fix_hotspot.sh` |
| 🎤 Mic button shows a message | Open **https://10.42.0.1:5443** (Advanced → Proceed). If that page doesn't open, run `bash tools/make_cert.sh && sudo systemctl restart vidyavoice` |
| No voice when listening | Phone volume up. Install the Google Text-to-Speech Hindi voice. |
| Running app.py in VS Code says "port in use" | The service is already running, so that's fine. Or stop it first: `sudo systemctl stop vidyavoice` |
| Server logs | `journalctl -u vidyavoice -n 50 --no-pager` |

**Backup:** copy the `data/` folder. `vidyavoice.db` holds the students and `question_bank.db` holds the questions.

## 🔌 API (for developers)
| Method | URL | Purpose |
|---|---|---|
| POST | /api/register · /api/logout | Login `{name, grade, avatar}` / logout |
| GET | /api/me | Student stats: stars, streak, accuracy, today, recent |
| GET | /api/subjects · /api/lessons/&lt;subject&gt; | Subjects and chapters for the student's class |
| GET | /api/quiz/&lt;chapter_id&gt;?n=10 | Random practice quiz (unseen questions, shuffled options) |
| GET | /api/test/&lt;subject or all&gt;?n=20&minutes=10 | Timed test |
| POST | /api/submit | `{lesson_id, subject, score, total, mode, answers[{id,correct}], time_taken}` |
| GET | /api/leaderboard?grade= · /api/dashboard · /api/config · /api/health | |
| * | /api/admin/… | stats, chapters, question, questions, import_csv, export_csv (header `X-Teacher-Pin`) |

## Chapters included

**Class 1**

- ➕ Maths: गिनती (Counting) · संख्याएँ 1–100 · जोड़ (20 तक) · घटाना (20 तक) · आकार (Shapes) · समय (Time) ⏰ · पैसे (Money)
- 🔬 Science: हमारा शरीर · जानवर और उनके घर · हमारा भोजन · सजीव और निर्जीव
- 📖 Hindi: स्वर (अ से औ) · व्यंजन (क से ह) · चित्र पहचानो · हिंदी गिनती (1–20)
- 🔤 English: Alphabet (ABC) · Picture Words · Colours (रंग) · Animals & Sounds · Number Words
- 🧠 Reasoning: पैटर्न पहचानो 🔴🔵 · कौन अलग है? · संख्या क्रम · अक्षर गिनो
- 🎨 Activity & GK: ⏰ समय गतिविधि · 🎨 रंग और आकार · 🐾 जानवरों की आवाज़ · 🧼 अच्छी आदतें

**Class 2**

- ➕ Maths: संख्याएँ 1000 तक · जोड़ (2 अंक) · घटाना (2 अंक) · गुणा (पहाड़े 2–5) · समय और घड़ी ⏰ · पैसे और हिसाब · मापन (Measurement)
- 🔬 Science: जानवर — क्या खाते हैं? · पेड़-पौधे · यातायात के साधन · मौसम और पानी
- 📖 Hindi: मात्राएँ · विलोम शब्द (आसान) · हिंदी गिनती (1–100) · अक्षर से शब्द
- 🔤 English: Opposites · One and Many · Rhyming Words · Spell the Word · a / an · Days & Months
- 🧠 Reasoning: पैटर्न और क्रम · बेमेल पहचानो · संबंध (Analogy) · वर्णमाला क्रम
- 🎨 Activity & GK: ⏰ समय गतिविधि · 👩‍⚕️ हमारे सहायक · 🚦 सुरक्षा के नियम · 🇮🇳 हमारा देश · 🐣 जानवर और बच्चे

**Class 3**

- ➕ Maths: संख्याएँ (4 अंक तक) · जोड़ (3 अंक) · घटाना (3 अंक) · गुणा (पहाड़े 2–10) · भाग (Division) · भिन्न (आधा, चौथाई) · समय — घंटा, मिनट ⏰ · पैसे — ख़रीदारी · पैटर्न (Patterns)
- 🔬 Science: सजीव-निर्जीव और जानवर · पौधे जो हम खाते हैं · शरीर और स्वास्थ्य · पानी · भोजन और स्रोत
- 📖 Hindi: वचन (एक-अनेक) · लिंग (पुल्लिंग-स्त्रीलिंग) · विलोम शब्द · मात्रा पहचान · पर्यायवाची (आसान)
- 🔤 English: Plurals (s / es / ies) · Gender (He / She) · is / am / are · Opposites · Word Meanings (हिंदी ↔ English) · Young Ones of Animals
- 🧠 Reasoning: संख्या श्रृंखला · बेमेल शब्द और संख्या · सादृश्यता (Analogy) · अक्षर श्रृंखला · दिशा ज्ञान 🧭
- 🎨 Activity & GK: ⏰ समय गतिविधि · 🇮🇳 राष्ट्रीय प्रतीक और दिवस · 🪔 त्योहार · 🏏 खेल-कूद · 🚑 सुरक्षा और आपात नंबर

**Class 4**

- ➕ Maths: बड़ी संख्याएँ · जोड़-घटाना (4 अंक) · गुणा (2 अंक × 2 अंक) · भाग और शेषफल · भिन्न — तुल्य और तुलना · परिमाप और क्षेत्रफल · समय और कैलेंडर ⏰📅 · पैसे — ऐकिक नियम
- 🔬 Science: जानवरों की दुनिया · पौधों का भोजन · भोजन के पोषक तत्व · पदार्थ की अवस्थाएँ · शरीर के अंग
- 📖 Hindi: पर्यायवाची शब्द · लिंग · वचन · शब्द भेद (संज्ञा, सर्वनाम…) · शुद्ध वर्तनी
- 🔤 English: Past Tense Verbs · Synonyms · Pronouns · Collective Nouns · Correct Spelling · Articles & is/am/are
- 🧠 Reasoning: श्रृंखला (Series) · वर्गीकरण (Classification) · सादृश्यता · कोडिंग-डिकोडिंग 🔐 · दिशा और दिन · क्रम और स्थान (Ranking)
- 🎨 Activity & GK: ⏰ समय गतिविधि · 🗺️ भारत — राज्य और राजधानियाँ · 🏛️ स्मारक और त्योहार · 🪐 सौरमंडल · 🏅 खेल और खिलाड़ी

**Class 5**

- ➕ Maths: लाख तक की संख्याएँ · गुणा-भाग (बड़ी संख्याएँ) · गुणज, गुणनखंड, HCF-LCM · भिन्न — जोड़ और घटाना · दशमलव (Decimals) · क्षेत्रफल, आयतन और कोण · प्रतिशत (Percentage) · समय — 24 घंटे की घड़ी ⏰
- 🔬 Science: पोषण और रोग · शरीर के तंत्र · पदार्थ और पानी · पौधे और आवास · प्रकाश, चुंबक, बिजली
- 📖 Hindi: मुहावरे · अनेक शब्दों के लिए एक शब्द · विलोम शब्द (कठिन) · व्याकरण मिश्रित · वर्तनी और पर्यायवाची
- 🔤 English: Tenses · Degrees of Comparison · Synonyms & Antonyms · One Word Substitution · Spelling & Meanings
- 🧠 Reasoning: श्रृंखला (कठिन) · सादृश्यता और वर्गीकरण · कोडिंग-डिकोडिंग · दिशा ज्ञान · रक्त संबंध (Relations) 👨‍👩‍👧 · क्रम, दिन और वर्णमाला
- 🎨 Activity & GK: ⏰ समय गतिविधि · 🗺️ भारत का भूगोल · 🧑‍🏫 महान व्यक्ति · 🚀 अंतरिक्ष · 🧠 सामान्य ज्ञान मिश्रण

**Class 6**

- ➕ Maths: पूर्णांक (Integers) · HCF, LCM और अभाज्य संख्याएँ · भिन्न और दशमलव · अनुपात और ऐकिक नियम · बीजगणित (Algebra) · ज्यामिति — कोण और क्षेत्रफल · सरलीकरण (BODMAS) · प्रतिशत, लाभ-हानि · समय, चाल और दूरी ⏰
- 🔬 Science: भोजन के घटक · पदार्थ और उनके गुण · पदार्थों को अलग करना · गति और मापन · शरीर में गति (जोड़) · प्रकाश, बिजली और चुंबक · सजीव और उनका परिवेश
- 📖 Hindi: मुहावरे (सभी) · एक शब्द · व्याकरण (शब्द भेद) · शब्द ज्ञान · शुद्ध वर्तनी
- 🔤 English: Tenses (All) · Parts of Speech · Vocabulary Builder · Grammar Mix · Spelling Bee 🐝
- 🧠 Reasoning: श्रृंखला (Series) · सादृश्यता और वर्गीकरण · कोडिंग-डिकोडिंग · दिशा और दूरी · रक्त संबंध · गणितीय संक्रियाएँ
- 🎨 Activity & GK: ⏰ समय गतिविधि · 🌍 विश्व — देश और राजधानियाँ · 💡 आविष्कार और खोज · 🪐 सौरमंडल और इसरो · 🧠 मेगा सामान्य ज्ञान
