# VidyaVoice v4 — Test Report

Run: 2026-10-01 11:47 · Duration: 51s · **102 passed, 0 failed, 0 skipped**


## 1. Generators

| | Check | Detail |
|---|---|---|
| ✅ | Chapter keys are unique | 199 chapters |
| ✅ | 6 subjects defined | english, ganit, gatividhi, hindi, tark, vigyan |
| ✅ | Every class 1–6 has every subject | 36/36 |
| ✅ | ⏰ Time-activity chapters for all classes | 12 chapters |
| ✅ | Generators never crash | 199 chapters × 300 samples |
| ✅ | Every generated question has 4 different options + valid answer | 59,159 questions checked |

## 2. Database

| | Check | Detail |
|---|---|---|
| ✅ | Question bank size | 1,247,841 active questions · 593 MB |
| ✅ | Fast-lookup indexes exist |  |
| ✅ | Chapter question counts are correct | 0 mismatched |
| ✅ | All classes have 6 subjects with questions | C1: 129,197 · C2: 183,683 · C3: 161,656 · C4: 254,414 · C5: 235,756 · C6: 283,135 |
| ✅ | Every stored question is valid (4 distinct options, answer A–D) | 50,000 random rows · 0 bad |
| ✅ | No duplicate questions inside a chapter |  |

## 3. Randomness

| | Check | Detail |
|---|---|---|
| ✅ | Correct answer is equally likely at A/B/C/D | 4,000 questions · A=25.6% B=25.5% C=24.8% D=24.2% · χ²=1.95 |
| ✅ | Same question → options shuffled every time | 24/24 possible orders seen in 300 loads |
| ✅ | After shuffling, the marked answer is still the right one |  |
| ✅ | No repeated question for a student (200 in a row) | 200 unique |
| ✅ | Two students get different question sets | overlap 0/10 |
| ✅ | Mixed test: subjects appear in random order | {'hindi': 17, 'ganit': 26, 'vigyan': 23, 'english': 21, 'gatividhi': 16, 'tark': 17} |
| ✅ | Small chapter: every question once, then new cycle | 44 questions · all seen in 5 quizzes, then restarted |

## 4. API

| | Check | Detail |
|---|---|---|
| ✅ | Home page loads |  |
| ✅ | Static file /static/css/app.css |  |
| ✅ | Static file /static/js/app.js |  |
| ✅ | Static file /static/js/voice.js |  |
| ✅ | Static file /static/fonts/baloo-2-devanagari-700-normal.woff2 |  |
| ✅ | /api/config |  |
| ✅ | /api/me before login → logged_in false |  |
| ✅ | Register needs a name |  |
| ✅ | Register student |  |
| ✅ | /api/me after login |  |
| ✅ | /api/subjects gives 6 subjects for class 3 | ['ganit', 'vigyan', 'hindi', 'english', 'tark', 'gatividhi'] |
| ✅ | /api/lessons/ganit |  |
| ✅ | Unknown subject → 404 |  |
| ✅ | /api/quiz returns 10 questions |  |
| ✅ | Quiz questions have 4 options + answer |  |
| ✅ | Next quiz has new questions |  |
| ✅ | /api/test/all (mega test) |  |
| ✅ | /api/test/<subject> |  |
| ✅ | /api/submit gives stars |  |
| ✅ | Stats updated (stars, accuracy, streak, today) |  |
| ✅ | /api/leaderboard marks me |  |
| ✅ | /api/dashboard |  |
| ✅ | Teacher API blocked without PIN |  |
| ✅ | Wrong PIN rejected |  |
| ✅ | Correct PIN accepted |  |
| ✅ | /api/admin/stats table |  |
| ✅ | Teacher adds a question |  |
| ✅ | Duplicate question refused |  |
| ✅ | Invalid options refused |  |
| ✅ | Teacher question appears in quiz |  |
| ✅ | Search teacher questions |  |
| ✅ | Hide (delete) a question |  |
| ✅ | CSV import | added 5 |
| ✅ | CSV export |  |
| ✅ | CSV template download |  |
| ✅ | Logout |  |
| ✅ | Submit without login → 401 |  |

## 5. Voice engine

| | Check | Detail |
|---|---|---|
| ✅ | Heard “सात” → option B |  |
| ✅ | Heard “twelve” → option C |  |
| ✅ | Heard “बारह” → option C |  |
| ✅ | Heard “बी” → option B |  |
| ✅ | Heard “ऑप्शन सी” → option C |  |
| ✅ | Heard “option D” → option D |  |
| ✅ | Heard “तीसरा” → option C |  |
| ✅ | Heard “पहला वाला” → option A |  |
| ✅ | Heard “दिल” → option A |  |
| ✅ | Heard “मोर” → option B |  |
| ✅ | Heard “सफेद” → option B |  |
| ✅ | Heard “दो घंटे पैंतालीस मिनट” → option B |  |
| ✅ | Heard “ए” → option D |  |
| ✅ | Heard “kitten” → option B |  |
| ✅ | Heard “bus” → option A |  |
| ✅ | Heard “गाय” → option B |  |
| ✅ | Heard “Mumbai” → no match |  |
| ✅ | Heard “कुछ भी नहीं पता” → no match |  |
| ✅ | Heard “100” → option A |  |
| ✅ | Heard “sunday” → option B |  |
| ✅ | Reads “7 × 5 = ?” naturally | 7 गुणा 5 बराबर कितना? |
| ✅ | Reads “12 ÷ 4 = ?” naturally | 12 भाग 4 बराबर कितना? |
| ✅ | Reads “गाय : दूध :: मुर्गी : ?” naturally | गाय और दूध, वैसे ही मुर्गी और ? |
| ✅ | Reads “पानी 100°C पर उबलता है” naturally | पानी 100 डिग्री सेल्सियस पर उबलता है |
| ✅ | Reads “मोर 🦚” naturally | मोर |

## 6. UI end-to-end

| | Check | Detail |
|---|---|---|
| ✅ | Login screen shows |  |
| ✅ | Empty name shows a friendly message |  |
| ✅ | Home shows 6 subject cards |  |
| ✅ | Font Baloo 2 loaded (offline) |  |
| ✅ | Quiz shows question + 4 options + mic + listen button |  |
| ✅ | Correct answer → green + praise sheet |  |
| ✅ | Wrong answer → red, right answer shown, hint |  |
| ✅ | Result screen: 8/10, 2 stars |  |
| ✅ | Answer review lists all 10 |  |
| ✅ | 'नए सवाल' gives a different set |  |
| ✅ | Voice answer path selects option |  |
| ✅ | Timed test shows countdown | ⏱️ 5:00 |
| ✅ | Timed test finishes → result |  |
| ✅ | Leaderboard shows me |  |
| ✅ | Teacher PIN opens dashboard |  |
| ✅ | Settings sheet opens |  |
| ✅ | Logout returns to login |  |
| ✅ | 100% offline: no request leaves the Raspberry Pi |  |
| ✅ | No JavaScript errors |  |

## 7. Speed

| | Check | Detail |
|---|---|---|
| ✅ | Chapter quiz (10 Qs) loads fast | 7.9 ms average · bank 1,247,841 questions (RPi ≈ 4–6× slower) |
| ✅ | Mega test (20 Qs from all chapters) loads fast | 74.6 ms average |
