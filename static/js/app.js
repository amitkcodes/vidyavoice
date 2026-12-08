/* ════════════════════════════════════════════════════════════════
   VidyaVoice v4 — App logic (screens, quiz, tests, leaderboard, teacher)
   Needs: voice.js (window.VV)
   ════════════════════════════════════════════════════════════════ */
(function () {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmt = n => Number(n || 0).toLocaleString("en-IN");
  const pick = a => a[Math.floor(Math.random() * a.length)];
  const compact = n => (n >= 100000 ? (n / 100000).toFixed(n >= 1000000 ? 0 : 1) + "L" : n >= 1000 ? (n / 1000).toFixed(n >= 10000 ? 0 : 1) + "k" : String(n || 0));
  const firstName = n => String(n || "").trim().split(/\s+/)[0];

  const AVATARS = ["🦁", "🐯", "🐼", "🐨", "🦊", "🐸", "🐵", "🦄", "🐧", "🦉", "🐘", "🦚"];
  const LETTERS = ["A", "B", "C", "D"];
  const HI_LETTERS = ["ए", "बी", "सी", "डी"];
  const SUBJ = {
    ganit:     { g1: "#22C55E", g2: "#15803D", en: "Maths",         emoji: "🔢" },
    vigyan:    { g1: "#3B82F6", g2: "#1D4ED8", en: "Science · EVS", emoji: "🔬" },
    hindi:     { g1: "#F97316", g2: "#C2410C", en: "Hindi",         emoji: "📖" },
    english:   { g1: "#8B5CF6", g2: "#5B21B6", en: "अंग्रेज़ी",       emoji: "🔤" },
    tark:      { g1: "#14B8A6", g2: "#0F766E", en: "Reasoning",     emoji: "🧠" },
    gatividhi: { g1: "#EC4899", g2: "#BE185D", en: "Activity · GK", emoji: "🎨" },
    all:       { g1: "#5B3DF5", g2: "#7C3AED", en: "All subjects",  emoji: "🏆" },
  };
  const sub = k => SUBJ[k] || { g1: "#5B3DF5", g2: "#4126D4", en: k, emoji: "📘" };
  const PRAISE_OK = [["शाबाश! 🎉", "बिल्कुल सही जवाब!"], ["बहुत बढ़िया! 🌟", "तुम तो कमाल हो!"], ["एकदम सही! ✅", "Great job!"],
    ["वाह! 🥳", "Superb! ऐसे ही आगे बढ़ो!"], ["Excellent! 🏅", "सही जवाब, शाबाश!"]];
  const PRAISE_BAD = [["कोई बात नहीं! 💪", "अगली बार पक्का सही होगा"], ["ओह! थोड़ा चूक गए 🙂", "गलती से ही सीखते हैं"],
    ["फिर कोशिश करेंगे! 🌱", "Hint पढ़ो और याद रखो"]];
  const OK_EMOJI = ["🎉", "🌟", "🥳", "🏅", "😄"], BAD_EMOJI = ["💪", "🙂", "🌱", "🤗"];

  const S = {
    me: null, grade: 3, avatar: AVATARS[0], cfg: {}, subjects: [], subject: null, subjMeta: null, lessons: [], lesson: null,
    quiz: null, qi: 0, score: 0, answered: false, picks: [], mode: "practice", kind: "lesson", testSubject: null,
    startedAt: 0, timer: null, deadline: 0, run: 0, pin: "", view: null, listening: false, finishing: false,
    testN: 20, testMin: 10, lbGrade: "mine", teacherOnly: false, qbOffset: 0, qbSubjects: [],
    prefs: { autoRead: true, sound: true, rate: 1 },
  };

  // ───────────────────────── storage (per-device conveniences only)
  function loadPrefs() {
    try { Object.assign(S.prefs, JSON.parse(localStorage.getItem("vv_prefs") || "{}")); } catch (_) {}
    VV.TTS.rate = S.prefs.rate;
  }
  function savePrefs() { try { localStorage.setItem("vv_prefs", JSON.stringify(S.prefs)); } catch (_) {} VV.TTS.rate = S.prefs.rate; }
  function lastLogin() { try { return JSON.parse(localStorage.getItem("vv_last") || "null"); } catch (_) { return null; } }
  function saveLast(o) { try { localStorage.setItem("vv_last", JSON.stringify(o)); } catch (_) {} }

  // ───────────────────────── API
  async function api(url, body, method) {
    method = method || (body ? "POST" : "GET");
    const o = { method, headers: { "X-Teacher-Pin": S.pin || "" } };
    if (body) { o.headers["Content-Type"] = "application/json"; o.body = JSON.stringify(body); }
    try {
      const r = await fetch(url, o);
      const j = await r.json().catch(() => ({ error: "Server error " + r.status }));
      if (!r.ok && !j.error) j.error = "Error " + r.status;
      return j;
    } catch (e) {
      return { error: "सर्वर से कनेक्ट नहीं हो पाया 📡 — WiFi जाँचो" };
    }
  }

  // ───────────────────────── toast / sheet / fx
  let toastT = null;
  function toast(msg, ms) {
    const t = $("#toast"); t.textContent = msg; t.classList.add("show");
    clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove("show"), ms || 2400);
  }
  function openSheet(html, onBind) {
    $("#sheet").innerHTML = '<div class="grab"></div>' + html;
    $("#overlay").classList.add("show");
    onBind && onBind($("#sheet"));
  }
  function closeSheet() { $("#overlay").classList.remove("show"); }

  let AC = null;
  function tone(seq) {
    if (!S.prefs.sound) return;
    try {
      AC = AC || new (window.AudioContext || window.webkitAudioContext)();
      if (AC.state === "suspended") AC.resume();
      let t = AC.currentTime + 0.01;
      seq.forEach(([f, d, type, v]) => {
        const o = AC.createOscillator(), g = AC.createGain();
        o.type = type || "sine"; o.frequency.value = f;
        g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(v || 0.16, t + 0.015);
        g.gain.exponentialRampToValueAtTime(0.0001, t + d);
        o.connect(g).connect(AC.destination); o.start(t); o.stop(t + d + 0.03);
        t += d * 0.8;
      });
    } catch (_) {}
  }
  const SFX = {
    ok: () => tone([[660, .12], [880, .12], [1320, .24]]),
    bad: () => tone([[260, .16, "triangle", .2], [190, .3, "triangle", .2]]),
    tap: () => tone([[560, .06, "square", .05]]),
    win: () => tone([[523, .13], [659, .13], [784, .13], [1047, .35]]),
  };
  function clearConfetti() {
    cancelAnimationFrame(confetti.raf);
    const c = $("#confetti"); c.getContext("2d").clearRect(0, 0, c.width, c.height);
  }
  function confetti(n) {
    if (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const c = $("#confetti"), x = c.getContext("2d");
    const W = c.width = innerWidth, H = c.height = innerHeight;
    const cols = ["#5B3DF5", "#FFC233", "#12B886", "#FF5A5F", "#2F9BFF", "#B04CFF", "#FF8A00"];
    const P = Array.from({ length: n || 120 }, () => ({
      x: W / 2 + (Math.random() - .5) * W * .35, y: H * .38, vx: (Math.random() - .5) * 15, vy: -Math.random() * 15 - 5,
      s: 6 + Math.random() * 8, r: Math.random() * 6, vr: (Math.random() - .5) * .35, c: pick(cols), rect: Math.random() < .6,
    }));
    let f = 0; cancelAnimationFrame(confetti.raf);
    (function loop() {
      x.clearRect(0, 0, W, H);
      P.forEach(p => {
        p.vy += .38; p.vx *= .99; p.x += p.vx; p.y += p.vy; p.r += p.vr;
        x.save(); x.translate(p.x, p.y); x.rotate(p.r); x.fillStyle = p.c;
        if (p.rect) x.fillRect(-p.s / 2, -p.s / 4, p.s, p.s / 2); else { x.beginPath(); x.arc(0, 0, p.s / 2.5, 0, 6.3); x.fill(); }
        x.restore();
      });
      if (++f < 160) confetti.raf = requestAnimationFrame(loop); else x.clearRect(0, 0, W, H);
    })();
  }
  const loader = t => `<div class="loader"><div style="text-align:center"><i style="display:block;margin:0 auto .5rem"></i>${t || "लोड हो रहा है…"}</div></div>`;

  // ───────────────────────── navigation
  const NAV_OF = { home: "home", subject: "home", lesson: "home", tests: "tests", board: "board", teacher: "teacher" };
  function show(v, push) {
    $$(".view").forEach(e => e.classList.toggle("active", e.id === "view-" + v));
    S.view = v;
    document.body.classList.toggle("focus-mode", v === "quiz" || v === "result");
    $$(".bnav button").forEach(b => b.classList.toggle("active", b.dataset.nav === NAV_OF[v]));
    window.scrollTo(0, 0);
    if (push !== false) { try { history.pushState({ v }, "", "#" + v); } catch (_) {} }
  }
  function stopAudio() { VV.stopSpeaking(); VV.stopListening(); S.listening = false; clearReading(); }
  function goTab(tab) {
    stopAudio(); stopTimer();
    if (tab === "home") { show("home"); renderHome(); }
    else if (tab === "tests") { show("tests"); renderTests(); }
    else if (tab === "board") { show("board"); renderBoard(); }
    else if (tab === "teacher") { show("teacher"); renderTeacherGate(); }
  }
  function goBack() {
    stopAudio();
    if (S.view === "lesson") show("subject");
    else if (S.view === "subject") goTab("home");
    else if (S.view === "quiz") askQuit();
    else if (S.view === "result") goTab("home");
    else if (S.view !== "home") goTab(S.teacherOnly ? "teacher" : "home");
  }
  window.addEventListener("popstate", () => {
    if (!S.me && !S.teacherOnly) return;
    if (S.view === "quiz") { try { history.pushState({ v: "quiz" }, "", "#quiz"); } catch (_) {} askQuit(); return; }
    if (S.view === "home") return;
    const v = S.view;
    stopAudio();
    if (v === "lesson") show("subject", false);
    else { show("home", false); renderHome(); }
  });

  // ───────────────────────── LOGIN
  function buildLogin() {
    $("#gradeRow").innerHTML = [1, 2, 3, 4, 5, 6].map(g =>
      `<button class="grade-btn" data-g="${g}" aria-label="कक्षा ${g}">${g}<small>कक्षा</small></button>`).join("");
    $("#avGrid").innerHTML = AVATARS.map(a => `<button class="av-btn" data-av="${a}" aria-label="avatar">${a}</button>`).join("");
    const last = lastLogin();
    if (last) { $("#lname").value = last.name || ""; S.grade = last.grade || 3; S.avatar = last.avatar || AVATARS[0]; }
    selectGrade(S.grade); selectAvatar(S.avatar);
    $("#gradeRow").addEventListener("click", e => { const b = e.target.closest(".grade-btn"); if (b) { selectGrade(+b.dataset.g); SFX.tap(); } });
    $("#avGrid").addEventListener("click", e => { const b = e.target.closest(".av-btn"); if (b) { selectAvatar(b.dataset.av); SFX.tap(); } });
    $("#loginBtn").addEventListener("click", doLogin);
    $("#lname").addEventListener("keydown", e => { if (e.key === "Enter") doLogin(); });
    $("#loginTeacher").addEventListener("click", () => {
      S.teacherOnly = true; document.body.classList.add("teacher-only");
      $("#view-login").classList.remove("active"); $("#app").classList.add("active");
      goTab("teacher");
    });
  }
  function selectGrade(g) { S.grade = g; $$(".grade-btn").forEach(b => b.classList.toggle("sel", +b.dataset.g === g)); }
  function selectAvatar(a) { S.avatar = a; $$(".av-btn").forEach(b => b.classList.toggle("sel", b.dataset.av === a)); }
  function showLogin() {
    S.me = null; S.teacherOnly = false; document.body.classList.remove("teacher-only", "focus-mode");
    $("#app").classList.remove("active"); $("#view-login").classList.add("active");
    $("#loginErr").textContent = "";
  }
  async function doLogin() {
    const name = $("#lname").value.trim();
    if (!name) { $("#loginErr").textContent = "✍️ पहले अपना नाम लिखो"; $("#lname").focus(); return; }
    const btn = $("#loginBtn"); btn.disabled = true;
    const r = await api("/api/register", { name, grade: S.grade, avatar: S.avatar });
    btn.disabled = false;
    if (r.error) { $("#loginErr").textContent = r.error; return; }
    saveLast({ name, grade: S.grade, avatar: S.avatar });
    const me = await api("/api/me");
    setMe(me); enterApp(true);
  }
  function setMe(me) {
    S.me = me; S.grade = me.grade;
    $("#classTxt").textContent = "कक्षा " + me.grade;
    $("#starTxt").textContent = fmt(me.stars);
  }
  function enterApp(fresh) {
    S.teacherOnly = false; document.body.classList.remove("teacher-only");
    $("#view-login").classList.remove("active"); $("#app").classList.add("active");
    goTab("home");
    if (fresh) setTimeout(() => VV.speak(`नमस्ते ${firstName(S.me.name)}! चलो आज कुछ नया सीखते हैं।`), 300);
  }

  // ───────────────────────── HOME
  function greet() {
    const h = new Date().getHours();
    return h < 12 ? "सुप्रभात! 🌅" : h < 17 ? "शुभ दोपहर! ☀️" : "शुभ संध्या! 🌆";
  }
  async function renderHome() {
    const me = await api("/api/me");
    if (me.logged_in) setMe(me); else if (!S.me) return showLogin();
    const m = S.me;
    $("#heroAv").textContent = m.avatar;
    $("#heroHi").textContent = `नमस्ते, ${firstName(m.name)}! 👋`;
    $("#heroSub").textContent = `कक्षा ${m.grade} · ${greet()}`;
    const goal = 3, done = Math.min(goal, m.today || 0);
    $("#goalArc").style.strokeDashoffset = String(163.4 * (1 - done / goal));
    $("#goalTxt").textContent = done >= goal ? "🏅" : `${done}/${goal}`;
    $(".goal small").textContent = done >= goal ? "लक्ष्य पूरा!" : "आज का लक्ष्य";
    $("#stStars").textContent = fmt(m.stars);
    $("#stStreak").textContent = m.streak || 0;
    $("#stAcc").textContent = (m.accuracy || 0) + "%";
    $("#stQuiz").textContent = fmt(m.quizzes);
    const subs = await api("/api/subjects");
    if (subs.error) { $("#subjGrid").innerHTML = `<div class="empty"><div class="ee">📡</div>${esc(subs.error)}</div>`; return; }
    S.subjects = subs;
    $("#qTotal").textContent = fmt(subs.reduce((a, s) => a + s.questions, 0)) + " सवाल";
    $("#subjGrid").innerHTML = subs.map(s => {
      const c = sub(s.key), p = s.lessons ? Math.round(s.completed / s.lessons * 100) : 0;
      return `<button class="subj" data-s="${s.key}" style="--g1:${c.g1};--g2:${c.g2}">
        <span class="si">${c.emoji}</span><span class="sn">${esc(s.name)}</span><span class="se">${esc(c.en)}</span>
        <span class="sm">${s.lessons} पाठ · ${fmt(s.questions)} सवाल</span>
        <span class="bar"><i style="width:${p}%"></i></span></button>`;
    }).join("") || `<div class="empty"><div class="ee">📭</div>इस कक्षा के लिए अभी सवाल नहीं हैं</div>`;
  }

  // ───────────────────────── SUBJECT / LESSON
  async function openSubject(key) {
    S.subject = key; stopAudio();
    const c = sub(key);
    show("subject");
    $("#subjHead").style.cssText = `--g1:${c.g1};--g2:${c.g2}`;
    $("#subjHead").innerHTML = `<span class="si">${c.emoji}</span><div><h2>…</h2><p>${esc(c.en)}</p></div>`;
    $("#lessonList").innerHTML = loader();
    const d = await api("/api/lessons/" + key);
    if (d.error) { $("#lessonList").innerHTML = `<div class="empty">${esc(d.error)}</div>`; return; }
    S.subjMeta = d; S.lessons = d.lessons;
    const pool = d.lessons.reduce((a, l) => a + l.pool_size, 0);
    $("#subjHead").innerHTML = `<span class="si">${c.emoji}</span><div><h2>${esc(d.subject)}</h2><p>${esc(c.en)} · कक्षा ${S.grade} · ${fmt(pool)} सवाल</p></div>`;
    $("#lessonCount").textContent = d.lessons.length + " पाठ";
    const lv = { 1: ["l1", "आसान"], 2: ["l2", "मध्यम"], 3: ["l3", "कठिन"] };
    $("#lessonList").innerHTML = d.lessons.map((l, i) => {
      const st = l.best_score ? l.best_score.stars : 0, L = lv[l.level] || lv[1];
      return `<button class="lesson" data-l="${l.id}">
        <span class="num" style="background:linear-gradient(145deg,${c.g1},${c.g2})">${i + 1}</span>
        <span style="min-width:0"><span class="lt">${esc(l.title)}</span>
          <span class="lm"><span class="lvl ${L[0]}">${L[1]}</span>${fmt(l.pool_size)} सवाल${l.best_score ? ` · Best ${l.best_score.score}/${l.best_score.total}` : ""}</span></span>
        <span class="lstars">${[0, 1, 2].map(k => `<span class="${k < st ? "on" : ""}">★</span>`).join("")}</span></button>`;
    }).join("") || `<div class="empty"><div class="ee">📭</div>अभी कोई पाठ नहीं</div>`;
  }
  function openLesson(id) {
    stopAudio();
    const l = S.lessons.find(x => String(x.id) === String(id)); if (!l) return;
    S.lesson = l;
    const c = sub(S.subject);
    $("#lessonHero").style.background = `linear-gradient(145deg,${c.g1},${c.g2})`;
    $("#lessonHero").innerHTML = `${l.example_visual ? `<div class="vis">${esc(l.example_visual)}</div>` : ""}<h2>${esc(l.title)}</h2>`;
    $("#lessonBody").textContent = l.content || "चलो इस पाठ के सवाल हल करते हैं! 🚀";
    $("#lessonNote").textContent = `हर बार ${l.quiz_count} नए random सवाल · कुल ${fmt(l.pool_size)} सवाल`;
    setReadBtn(false);
    show("lesson");
  }
  function setReadBtn(on) {
    $("#readLessonBtn").innerHTML = on ? "⏹️ रोको" : '<svg width="22" height="22"><use href="#i-speaker"/></svg> पाठ सुनो';
    $("#readLessonBtn").dataset.on = on ? "1" : "";
  }
  function readLesson() {
    if ($("#readLessonBtn").dataset.on) { VV.stopSpeaking(); setReadBtn(false); return; }
    const l = S.lesson; if (!l) return;
    const ok = VV.speak([{ text: l.title }, { text: l.content }], { onDone: () => setReadBtn(false) });
    if (ok) setReadBtn(true); else toast("🔇 इस फ़ोन में पढ़कर सुनाने की आवाज़ नहीं मिली");
  }

  // ───────────────────────── QUIZ
  const cur = () => S.quiz && S.quiz.questions[S.qi];
  function badQuiz(d) {
    if (d.error || !d.questions || !d.questions.length) { toast(d.error || "सवाल नहीं मिले 📭"); return true; }
    return false;
  }
  async function startLessonQuiz() {
    S.kind = "lesson"; S.mode = "practice";
    const d = await api(`/api/quiz/${S.lesson.id}?n=${S.cfg.quiz_size || 10}`);
    if (!badQuiz(d)) beginQuiz(d);
  }
  async function startQuick() {
    S.kind = "quick"; S.mode = "practice";
    const d = await api("/api/test/all?n=10&minutes=10");
    if (badQuiz(d)) return;
    d.lesson_id = "quick_all"; d.title = "⚡ झटपट खेल";
    beginQuiz(d);
  }
  async function startTest(subject) {
    S.kind = "test"; S.mode = "test"; S.testSubject = subject;
    const d = await api(`/api/test/${subject}?n=${S.testN}&minutes=${S.testMin}`);
    if (badQuiz(d)) return;
    S.deadline = Date.now() + d.minutes * 60000;
    beginQuiz(d);
    $("#timer").classList.add("show"); tick();
    S.timer = setInterval(tick, 1000);
    toast(`⏱️ ${d.questions.length} सवाल · ${d.minutes} मिनट — शुभकामनाएँ!`);
  }
  function beginQuiz(d) {
    stopAudio(); stopTimer();
    S.quiz = d; S.qi = 0; S.score = 0; S.run = 0; S.finishing = false;
    S.picks = new Array(d.questions.length).fill(null);
    S.startedAt = Date.now();
    $("#timer").classList.remove("show", "low");
    $("#segs").innerHTML = d.questions.map(() => "<i></i>").join("");
    show("quiz");
    renderQ();
  }
  function updateSegs() {
    $$("#segs i").forEach((e, k) => {
      const p = S.picks[k];
      e.className = p ? (S.mode === "test" ? "done" : (p.ok ? "ok" : "bad")) : (k === S.qi ? "cur" : "");
    });
    const n = S.quiz.questions.length, answered = S.picks.filter(Boolean).length;
    $("#qScore").textContent = S.mode === "test" ? `✍️ ${answered}/${n}` : `⭐ ${S.score}`;
  }
  function renderQ() {
    const q = cur(); if (!q) return;
    const n = S.quiz.questions.length;
    S.answered = false; hideFb(); stopAudio(); setVoice("idle"); clearConfetti();
    $("#qCount").textContent = `सवाल ${S.qi + 1} / ${n}`;
    updateSegs();
    const c = sub(q.subject);
    $("#qTag").textContent = `${c.emoji} ${q.chapter || S.quiz.title || ""}`;
    const t = $("#qText");
    t.textContent = q.q;
    t.className = "qtext" + (q.q.length > 120 ? " xlong" : q.q.length > 60 ? " long" : "");
    const short = q.options.every(o => String(o).length <= 12);
    const box = $("#opts");
    box.className = "opts" + (short ? " grid2" : "");
    box.innerHTML = q.options.map((o, i) =>
      `<button class="opt" data-i="${i}" aria-label="विकल्प ${LETTERS[i]}: ${esc(o)}"><span class="ol">${LETTERS[i]}</span><span class="ot">${esc(o)}</span><span class="om"></span></button>`).join("");
    $("#combo").classList.remove("show");
    if (S.prefs.autoRead) {
      const at = S.qi;
      setTimeout(() => { if (S.view === "quiz" && S.qi === at && !S.answered && !S.listening) readQuestion(); }, 450);
    }
  }
  function clearReading() {
    $$(".opt.reading,.qtext.reading").forEach(e => e.classList.remove("reading"));
    const lb = $("#listenBtn"); lb && lb.classList.remove("speaking");
  }
  function readQuestion() {
    const q = cur(); if (!q) return;
    const en = VV.isEnglish(q.q + " " + q.options.join(" "));
    const lang = en ? "en-IN" : "hi-IN";
    const spoken = q.spoken_q && /[ऀ-ॿ]/.test(q.spoken_q) ? q.spoken_q : q.q;
    const btns = $$("#opts .opt");
    const parts = [{ text: spoken, el: $("#qText"), lang }];
    q.options.forEach((o, i) => parts.push({ text: (en ? `Option ${LETTERS[i]}. ` : `${HI_LETTERS[i]}. `) + o, el: btns[i], lang }));
    $("#listenBtn").classList.add("speaking");
    const ok = VV.speak(parts, {
      onStart: (i, p) => { $$(".opt.reading,.qtext.reading").forEach(e => e.classList.remove("reading")); p.el && p.el.classList.add("reading"); },
      onDone: clearReading,
    });
    if (!ok) { clearReading(); }
  }
  function micTap() {
    if (S.answered || !cur()) return;
    const sup = VV.micSupport();
    if (sup !== "ok") { showMicHelp(sup); return; }
    if (S.listening) { VV.stopListening(); S.listening = false; setVoice("idle"); return; }
    VV.stopSpeaking(); clearReading();
    const q = cur();
    S.listening = true;
    VV.listen({
      lang: VV.isEnglish(q.options.join(" ")) ? "en-IN" : "hi-IN",
      onState: (st, x) => {
        if (st === "listening") setVoice("listening");
        else if (st === "heard") setVoice("heard", x);
        else if (st === "error") { S.listening = false; setVoice("error", x); }
        else if (st === "end") { S.listening = false; setVoice("silent"); }
      },
      onFinal: alts => {
        S.listening = false;
        if (S.answered || cur() !== q) return;
        const m = VV.matchAnswer(alts, q.options);
        if (m.idx > -1) { setVoice("matched", m.heard); selectAns(m.idx, "voice"); }
        else { setVoice("nomatch", alts[0]); VV.speak("समझ नहीं आया, फिर से बोलो या विकल्प टैप करो।"); }
      },
    });
  }
  function setVoice(state, text) {
    const v = $("#voice"), st = $("#vStatus"), h = $("#vHeard"), hint = $("#vHint");
    v.classList.toggle("on", state === "listening" || state === "heard");
    const micOk = VV.micSupport() === "ok";
    const map = {
      idle: micOk ? "🎤 माइक दबाओ और जवाब बोलो" : "👆 विकल्प टैप करो — या 🎤 दबाओ",
      listening: "👂 सुन रहा हूँ… अब बोलो!",
      heard: "👂 सुन रहा हूँ…",
      matched: "✅ समझ गया!",
      nomatch: "🤔 समझ नहीं आया — फिर बोलो या टैप करो",
      silent: "🔇 कुछ सुनाई नहीं दिया — फिर से माइक दबाओ",
      error: ({ "no-speech": "🔇 आवाज़ नहीं आई — फिर से माइक दबाओ", "not-allowed": "⚠️ माइक की अनुमति (Allow) दो",
        "network": "📡 इस फ़ोन पर आवाज़ पहचान के लिए इंटरनेट चाहिए — टैप करके जवाब दो", "audio-capture": "🎤 माइक नहीं मिला",
        "aborted": "🎤 माइक दबाओ और जवाब बोलो" })[text] || "⚠️ माइक में दिक्कत — टैप करके जवाब दो",
    };
    st.textContent = map[state] || map.idle;
    hint.textContent = micOk ? 'विकल्प बोलो — या "A", "B", "पहला", "दूसरा"…' : "आवाज़ से जवाब कैसे दें? 🎤 दबाकर देखो";
    if ((state === "heard" || state === "matched" || state === "nomatch") && text) {
      h.textContent = (state === "heard" ? "" : "तुमने कहा: ") + `“${text}”`; h.classList.add("show");
    } else if (state === "idle" || state === "listening") h.classList.remove("show");
  }
  function showMicHelp(sup) {
    const https = S.cfg.https_port;
    let body;
    if (sup === "insecure") {
      body = `<p style="font-weight:600">फ़ोन का ब्राउज़र सिर्फ़ <b>सुरक्षित (https)</b> पेज पर माइक चालू करने देता है।</p>` +
        (https ? `<a class="btn mint block" style="margin-top:.9rem" href="https://${location.hostname}:${https}/">🎤 आवाज़ वाला पेज खोलो</a>
           <p class="note" style="margin-top:.6rem">पहली बार चेतावनी आएगी: <b>Advanced → Proceed</b> दबाओ। फिर अपना नाम डालकर खेलो।</p>`
               : `<p class="note" style="margin-top:.6rem">शिक्षक: Raspberry Pi पर चलाएँ <b>bash tools/make_cert.sh</b> और सर्वर restart करें। फिर https://10.42.0.1:5443 खोलें।</p>`);
    } else {
      body = `<p style="font-weight:600">इस ब्राउज़र में आवाज़ पहचान (speech recognition) नहीं है। <b>Google Chrome</b> में खोलो।</p>`;
    }
    openSheet(`<h3>🎤 आवाज़ से जवाब</h3>${body}<p class="note" style="margin-top:.8rem">तब तक विकल्प पर 👆 टैप करके जवाब दो — सब कुछ वैसे ही चलेगा!</p>
      <button class="btn ghost block" style="margin-top:.8rem" data-close>ठीक है 👍</button>`);
  }
  function selectAns(i, via) {
    if (S.answered || !S.quiz) return;
    const q = cur(); if (!q) return;
    S.answered = true; stopAudio();
    const ok = i === q.answer;
    S.picks[S.qi] = { i, ok, via: via || "tap" };
    const btns = $$("#opts .opt");
    btns.forEach(b => (b.disabled = true));
    if (S.mode === "test") {
      btns[i].classList.add("picked"); SFX.tap(); updateSegs();
      setTimeout(nextQ, 550);
      return;
    }
    if (ok) {
      S.score++; S.run++;
      btns[i].classList.add("correct"); btns[i].querySelector(".om").textContent = "✅";
      SFX.ok(); confetti(70);
      if (S.run >= 3) { const cb = $("#combo"); cb.textContent = `🔥 ${S.run} लगातार सही!`; cb.classList.remove("show"); void cb.offsetWidth; cb.classList.add("show"); }
    } else {
      S.run = 0;
      btns[i].classList.add("wrong"); btns[i].querySelector(".om").textContent = "❌";
      btns[q.answer].classList.add("correct"); btns[q.answer].querySelector(".om").textContent = "✅";
      SFX.bad();
    }
    btns.forEach((b, k) => { if (k !== i && k !== q.answer) b.classList.add("dim"); });
    updateSegs();
    showFb(ok, q);
  }
  let fbSpeech = "";
  function showFb(ok, q) {
    const [t, s] = pick(ok ? PRAISE_OK : PRAISE_BAD);
    const fb = $("#fb");
    fb.className = "fb show " + (ok ? "good" : "bad");
    $("#fbEmoji").textContent = pick(ok ? OK_EMOJI : BAD_EMOJI);
    $("#fbTitle").textContent = t;
    const right = `${LETTERS[q.answer]}) ${q.options[q.answer]}`;
    $("#fbSub").textContent = ok ? s : `सही जवाब: ${right}`;
    const showHint = !ok && q.hint;
    $("#fbHint").classList.toggle("hidden", !showHint);
    $("#fbHintTxt").textContent = q.hint || "";
    const last = S.qi >= S.quiz.questions.length - 1;
    const nb = $("#fbNext");
    nb.textContent = last ? "🎉 नतीजा देखो" : "आगे बढ़ो →";
    nb.className = "btn " + (ok ? "mint" : "coral");
    fbSpeech = ok ? t : `सही जवाब है ${q.options[q.answer]}। ${q.hint || ""}`;
    VV.speak(fbSpeech);
    setTimeout(() => nb.focus({ preventScroll: true }), 50);
  }
  function hideFb() { $("#fb").classList.remove("show"); }
  function nextQ() {
    if (!S.quiz) return;
    hideFb(); VV.stopSpeaking();
    S.qi++;
    if (S.qi >= S.quiz.questions.length) finishQuiz(false); else renderQ();
  }
  function tick() {
    const left = Math.max(0, Math.round((S.deadline - Date.now()) / 1000));
    const t = $("#timer");
    t.textContent = `⏱️ ${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}`;
    t.classList.toggle("low", left <= 60);
    if (left === 60) VV.speak("एक मिनट बाकी है!");
    if (left <= 0) { stopTimer(); toast("⏰ समय खत्म!"); finishQuiz(true); }
  }
  function stopTimer() { if (S.timer) { clearInterval(S.timer); S.timer = null; } }
  function askQuit() {
    openSheet(`<h3>🤔 Quiz छोड़ना है?</h3><p style="font-weight:600;color:var(--ink-2)">अभी तक के जवाब सेव नहीं होंगे।</p>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:.6rem;margin-top:1rem">
      <button class="btn ghost" data-close>▶ जारी रखो</button><button class="btn coral" id="quitYes">🚪 छोड़ो</button></div>`,
    sh => $("#quitYes", sh).addEventListener("click", () => {
      closeSheet(); stopTimer(); stopAudio(); hideFb(); S.quiz = null;
      if (S.kind === "lesson" && S.lesson) show("lesson"); else if (S.kind === "test") goTab("tests"); else goTab("home");
    }));
  }
  async function finishQuiz(timeUp) {
    if (S.finishing || !S.quiz) return;
    S.finishing = true; stopTimer(); stopAudio(); hideFb();
    const qs = S.quiz.questions, total = qs.length;
    const score = S.picks.filter(p => p && p.ok).length;
    const answers = qs.map((q, k) => (S.picks[k] ? { id: q.id, correct: S.picks[k].ok } : null)).filter(Boolean);
    const secs = Math.round((Date.now() - S.startedAt) / 1000);
    const r = await api("/api/submit", {
      lesson_id: String(S.quiz.lesson_id), subject: S.quiz.subject_key || S.subject || "all",
      score, total, mode: S.mode, answers, time_taken: secs,
    });
    S.finishing = false;
    if (r.error) { toast(r.error); if (/login/i.test(r.error)) return showLogin(); return goTab("home"); }
    renderResult(r, { score, total, timeUp, secs });
  }
  function renderResult(r, x) {
    show("result");
    const stars = r.stars, pct = r.percentage;
    $("#resEmoji").textContent = { 3: "🏆", 2: "🎉", 1: "🌱" }[stars] || "🎉";
    $("#resStars").innerHTML = [0, 1, 2].map(k => `<span class="${k < stars ? "on" : ""}">★</span>`).join("");
    const arc = $("#resArc");
    arc.style.transition = "none"; arc.style.strokeDashoffset = "389.6"; void arc.getBoundingClientRect();
    arc.style.transition = ""; setTimeout(() => (arc.style.strokeDashoffset = String(389.6 * (1 - pct / 100))), 60);
    let k = 0; const step = Math.max(1, Math.ceil(pct / 25));
    const cnt = setInterval(() => { k = Math.min(pct, k + step); $("#resPct").textContent = k + "%"; if (k >= pct) clearInterval(cnt); }, 40);
    $("#resScore").textContent = `${x.score}/${x.total} सही`;
    $("#resMsg").textContent = (x.timeUp ? "⏰ समय खत्म! " : "") + r.message;
    const wrong = S.picks.filter(p => p && !p.ok).length, skipped = x.total - S.picks.filter(Boolean).length;
    const mm = `${Math.floor(x.secs / 60)}:${String(x.secs % 60).padStart(2, "0")}`;
    $("#resChips").innerHTML = `<span class="chip" style="background:var(--mint-l);color:var(--mint-d)">✅ ${x.score} सही</span>
      <span class="chip" style="background:var(--coral-l);color:var(--coral-d)">❌ ${wrong} गलत</span>
      ${skipped ? `<span class="chip" style="background:#EEE;color:#555">⏭️ ${skipped} छूटे</span>` : ""}
      <span class="chip">⏱️ ${mm}</span><span class="chip" style="background:var(--sun-l);color:#8A5A00">⭐ +${stars}</span>`;
    $("#resRetry").textContent = S.kind === "test" ? "🔄 फिर से टेस्ट" : "🔄 नए सवाल";
    $("#review").classList.add("hidden");
    $("#resReviewBtn").textContent = "📋 सारे जवाब देखो";
    $("#review").innerHTML = S.quiz.questions.map((q, k) => {
      const p = S.picks[k], cls = !p ? "skip" : p.ok ? "" : "bad";
      const mine = p ? `${LETTERS[p.i]}) ${esc(q.options[p.i])}` : "—";
      return `<div class="rv ${cls}"><div class="rq">${k + 1}. ${esc(q.q)}</div>
        <div class="ra">${p && p.ok ? "✅" : p ? "❌" : "⏭️"} तुम्हारा: <b class="${p && p.ok ? "ok" : "no"}">${mine}</b>
        ${p && p.ok ? "" : ` · सही: <b class="ok">${LETTERS[q.answer]}) ${esc(q.options[q.answer])}</b>`}
        ${p && p.via === "voice" ? " · 🎤" : ""}</div></div>`;
    }).join("");
    if (S.me) { S.me.stars = (S.me.stars || 0) + stars; $("#starTxt").textContent = fmt(S.me.stars); const sp = $("#starPill"); sp.classList.remove("bump"); void sp.offsetWidth; sp.classList.add("bump"); }
    SFX.win(); if (stars === 3) confetti(170);
    setTimeout(() => VV.speak(`${r.message}. तुमने ${x.total} में से ${x.score} सही किए।`), 500);
  }
  function retry() {
    if (S.kind === "test") startTest(S.testSubject);
    else if (S.kind === "quick") startQuick();
    else startLessonQuiz();
  }

  // ───────────────────────── TESTS
  async function renderTests() {
    $("#testClass").textContent = `कक्षा ${S.grade}`;
    $("#segN").innerHTML = [10, 20, 30, 50].map(n => `<button data-n="${n}" class="${n === S.testN ? "sel" : ""}">${n}</button>`).join("");
    $("#segMin").innerHTML = [5, 10, 15, 20, 30].map(n => `<button data-m="${n}" class="${n === S.testMin ? "sel" : ""}">${n} मिनट</button>`).join("");
    if (!S.subjects.length) { const s = await api("/api/subjects"); if (!s.error) S.subjects = s; }
    $("#testGrid").innerHTML = S.subjects.map(s => {
      const c = sub(s.key);
      return `<button class="tcard" data-t="${s.key}" style="--c:${c.g1}"><span class="ti">${c.emoji}</span><span><b>${esc(s.name)}</b><span>${esc(c.en)} Test</span></span></button>`;
    }).join("");
    const me = await api("/api/me");
    if (me.logged_in) setMe(me);
    const tests = ((S.me && S.me.recent) || []).filter(r => r.mode === "test");
    $("#testHist").innerHTML = tests.length ? tests.map(r => {
      const key = (r.lesson_id || "").replace(/^test_/, ""), c = sub(key);
      const nm = key === "all" ? "मेगा टेस्ट" : ((S.subjects.find(s => s.key === key) || {}).name || c.en);
      return `<div class="h"><span>${c.emoji}</span><span>${esc(nm)}</span><span style="color:var(--muted);font-size:.8rem">${esc((r.completed_at || "").slice(0, 16))}</span>
        <span class="hs">${"★".repeat(r.stars)} ${r.score}/${r.total}</span></div>`;
    }).join("") : `<div class="empty"><div class="ee">📝</div>अभी कोई टेस्ट नहीं दिया — पहला टेस्ट दो!</div>`;
  }

  // ───────────────────────── LEADERBOARD
  async function renderBoard() {
    $$("#lbSeg button").forEach(b => b.classList.toggle("sel", b.dataset.g === S.lbGrade));
    $("#podium").innerHTML = ""; $("#lbList").innerHTML = loader();
    const g = S.lbGrade === "mine" ? S.grade : "";
    const d = await api("/api/leaderboard" + (g ? `?grade=${g}` : ""));
    if (d.error) { $("#lbList").innerHTML = `<div class="empty">${esc(d.error)}</div>`; return; }
    if (!d.length) { $("#lbList").innerHTML = `<div class="empty"><div class="ee">🏁</div>अभी कोई खिलाड़ी नहीं — पहले तुम बनो चैंपियन!</div>`; return; }
    const top = d.slice(0, 3), order = [top[1], top[0], top[2]], cls = ["p2", "p1", "p3"], rank = [2, 1, 3];
    $("#podium").innerHTML = order.map((s, k) => s ? `<div class="pod ${cls[k]}">
        <div class="pav">${k === 1 ? '<span class="crown">👑</span>' : ""}${esc(s.avatar)}</div>
        <div class="pn">${esc(firstName(s.name))}${s.me ? " (तुम)" : ""}</div><div class="ps">⭐ ${fmt(s.total_stars)}</div>
        <div class="block">${rank[k]}</div></div>` : "<div></div>").join("");
    $("#lbList").innerHTML = d.slice(3).map((s, k) => `<div class="lb ${s.me ? "me" : ""}"><span class="rk">${k + 4}</span><span class="la">${esc(s.avatar)}</span>
      <span><div class="ln">${esc(s.name)}${s.me ? " (तुम)" : ""}</div><div class="lc">कक्षा ${s.class_grade} · ${s.lessons_done} पाठ</div></span>
      <span class="ls">⭐ ${fmt(s.total_stars)}</span></div>`).join("");
  }

  // ───────────────────────── TEACHER
  let pinVal = "";
  function renderTeacherGate() {
    if (S.pin) { $("#pinCard").classList.add("hidden"); $("#teacherPanel").classList.remove("hidden"); loadTeacher(); return; }
    $("#pinCard").classList.remove("hidden"); $("#teacherPanel").classList.add("hidden");
    pinVal = ""; drawPin();
    $("#keypad").innerHTML = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "⌫", "0", "✓"].map(k =>
      `<button data-k="${k}" class="${k === "✓" ? "kok" : ""}" aria-label="${k === "⌫" ? "delete" : k === "✓" ? "enter" : k}">${k}</button>`).join("");
  }
  function drawPin(err) {
    const n = Math.max(4, pinVal.length);
    $("#pinDots").className = "pin-dots" + (err ? " err" : "");
    $("#pinDots").innerHTML = Array.from({ length: n }, (_, i) => `<i class="${i < pinVal.length ? "on" : ""}"></i>`).join("");
  }
  function pinKey(k) {
    if (k === "⌫") pinVal = pinVal.slice(0, -1);
    else if (k === "✓") return checkPin();
    else if (pinVal.length < 12) pinVal += k;
    drawPin();
  }
  async function checkPin() {
    const r = await fetch("/api/admin/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ pin: pinVal }) }).catch(() => null);
    if (r && r.ok) { S.pin = pinVal; pinVal = ""; renderTeacherGate(); toast("✅ Teacher mode खुल गया"); }
    else { drawPin(true); SFX.bad(); setTimeout(() => { pinVal = ""; drawPin(); }, 700); }
  }
  function tTab(id) {
    $$(".t-tab").forEach(t => t.classList.toggle("active", t.dataset.tab === id));
    $$(".t-pane").forEach(p => p.classList.toggle("active", p.id === "tp-" + id));
    if (id === "ov") loadTeacher();
    if (id === "qb") loadQbStats();
    if (id === "add") loadQbStats().then(() => loadChapters("a"));
  }
  async function loadTeacher() {
    const d = await api("/api/dashboard");
    if (d.error) return toast(d.error);
    $("#kpis").innerHTML = [["👧", d.total_students, "कुल छात्र"], ["📝", d.total_attempts, "Quiz / Test"], ["⭐", d.avg_stars, "औसत Stars"], ["🗄️", fmt(d.total_questions), "कुल सवाल"]]
      .map(([i, v, k]) => `<div class="card kpi"><div class="ki">${i}</div><div class="kv">${v}</div><div class="kk">${k}</div></div>`).join("");
    $("#tBars").innerHTML = d.subject_breakdown.map(s => `<div class="brow"><div class="bl"><span>${esc(s.icon)} ${esc(s.subject)}</span>
      <span style="color:var(--muted)">${s.avg_score}% · ${s.attempts} बार</span></div><div class="bt"><i style="width:${s.avg_score}%"></i></div></div>`).join("");
    $("#tRecent").innerHTML = d.recent_activity.map(r => `<div class="ar"><span style="font-size:1.3rem">${esc(r.avatar)}</span>
      <span><b>${esc(r.name)}</b><br><span style="color:var(--muted);font-size:.8rem">कक्षा ${r.class_grade} · ${esc(sub(r.subject).en)}${r.mode === "test" ? " · ⏱️ Test" : ""}</span></span>
      <span class="as">${"⭐".repeat(r.stars)} ${r.score}/${r.total}</span></div>`).join("") || `<div class="ar" style="color:var(--muted)">अभी कोई गतिविधि नहीं</div>`;
  }
  async function loadQbStats() {
    const d = await api("/api/admin/stats");
    if (d.error) return toast(d.error);
    S.qbSubjects = d.subjects;
    const opts = d.subjects.map(s => `<option value="${s.key}">${esc(s.icon)} ${esc(s.name)}</option>`).join("");
    const qs = $("#qbSubject"), keepQ = qs.value; qs.innerHTML = '<option value="">सभी</option>' + opts; qs.value = keepQ;
    const as = $("#aSubject"), keepA = as.value; as.innerHTML = opts; if (keepA) as.value = keepA;
    const src = Object.entries(d.by_source).map(([k, v]) => `${k}: ${fmt(v)}`).join(" · ");
    $("#qbInfo").innerHTML = `कुल <b>${fmt(d.total)}</b> सवाल · DB ${d.db_mb} MB · ${esc(src)}`;
    $("#qbTable").innerHTML = "<tr><th>कक्षा</th>" + d.subjects.map(s => `<th>${esc(sub(s.key).emoji)}</th>`).join("") + "<th>कुल</th></tr>" +
      d.table.map(r => `<tr><td><b>${r.class}</b></td>${d.subjects.map(s => `<td title="${fmt(r[s.key])}">${compact(r[s.key])}</td>`).join("")}<td title="${fmt(r.total)}"><b>${compact(r.total)}</b></td></tr>`).join("");
  }
  async function loadChapters(which) {
    const a = which === "a";
    const g = $(a ? "#aGrade" : "#qbGrade").value, s = $(a ? "#aSubject" : "#qbSubject").value;
    const sel = $(a ? "#aChapter" : "#qbChapter");
    if (!a && (!g || !s)) { sel.innerHTML = '<option value="">सभी</option>'; return; }
    const list = await api(`/api/admin/chapters?grade=${g}&subject=${s}`);
    if (list.error) return;
    sel.innerHTML = (a ? "" : '<option value="">सभी</option>') + list.map(c => `<option value="${c.id}">${esc(c.title)} (${fmt(c.q_count)})</option>`).join("");
  }
  async function searchQb(append) {
    if (!append) S.qbOffset = 0;
    const p = new URLSearchParams({ grade: $("#qbGrade").value, subject: $("#qbSubject").value, chapter_id: $("#qbChapter").value,
      source: $("#qbSource").value, search: $("#qbSearch").value, limit: 50, offset: S.qbOffset });
    const list = await api("/api/admin/questions?" + p);
    if (list.error) return toast(list.error);
    const html = list.map(q => `<div class="card qb" id="qbi${q.id}"><div class="qq">${esc(q.q)}</div>
      <div class="qo">${q.options.map((o, i) => i === q.answer ? `<b>${LETTERS[i]}) ${esc(o)} ✔</b>` : `${LETTERS[i]}) ${esc(o)}`).join(" &nbsp; ")}</div>
      <div class="qm"><span>#${q.id} · कक्षा ${q.class_grade} · ${esc(q.chapter)} · ${q.source} · कठिनाई ${q.difficulty}</span>
      <button class="btn coral sm" data-del="${q.id}">🗑️</button></div></div>`).join("");
    const box = $("#qbList");
    box.innerHTML = (append ? box.innerHTML : "") + (html || (append ? "" : '<div class="empty">कोई सवाल नहीं मिला</div>'));
    $("#qbMore").classList.toggle("hidden", list.length !== 50);
  }
  function renderPreview() {
    const q = $("#aQ").value.trim() || "यहाँ सवाल दिखेगा…";
    const o = [0, 1, 2, 3].map(i => $("#aO" + i).value.trim() || "विकल्प " + LETTERS[i]);
    const ans = "ABCD".indexOf($("#aAns").value);
    $("#aPreview").innerHTML = `<div class="qtext">${esc(q)}</div><div class="opts${o.every(x => x.length <= 12) ? " grid2" : ""}">${o.map((x, i) =>
      `<div class="opt${i === ans ? " correct" : ""}"><span class="ol">${LETTERS[i]}</span><span class="ot">${esc(x)}</span></div>`).join("")}</div>`;
  }
  async function saveQuestion() {
    const m = $("#aMsg");
    const body = { grade: $("#aGrade").value, subject: $("#aSubject").value, q: $("#aQ").value,
      options: [0, 1, 2, 3].map(i => $("#aO" + i).value), answer: $("#aAns").value, difficulty: $("#aDiff").value,
      hint: $("#aHint").value, spoken_q: $("#aSpoken").value };
    const nc = $("#aNewChapter").value.trim();
    if (nc) body.chapter = nc; else body.chapter_id = $("#aChapter").value;
    const r = await api("/api/admin/question", body);
    if (r.ok) {
      m.className = "fmsg ok"; m.textContent = `✅ सवाल सेव हो गया! (#${r.id}) — बच्चों को अगली Quiz में मिलेगा`;
      ["aQ", "aO0", "aO1", "aO2", "aO3", "aHint", "aSpoken"].forEach(i => ($("#" + i).value = ""));
      renderPreview(); $("#aQ").focus();
      if (nc) { $("#aNewChapter").value = ""; await loadChapters("a"); $("#aChapter").value = r.chapter_id; }
    } else { m.className = "fmsg err"; m.textContent = "❌ " + (r.error || "Error"); }
  }
  async function uploadCsv() {
    const f = $("#csvFile").files[0], m = $("#csvMsg");
    if (!f) { m.className = "fmsg err"; m.textContent = "पहले CSV file चुनो"; return; }
    const fd = new FormData(); fd.append("file", f);
    m.className = "fmsg"; m.textContent = "⏳ Import हो रहा है…";
    let r;
    try { r = await (await fetch("/api/admin/import_csv", { method: "POST", headers: { "X-Teacher-Pin": S.pin }, body: fd })).json(); }
    catch (_) { r = { error: "Upload failed" }; }
    if (r.error) { m.className = "fmsg err"; m.textContent = "❌ " + r.error; return; }
    m.className = "fmsg ok";
    m.textContent = `✅ जोड़े गए: ${r.added}   🔁 Duplicate: ${r.duplicates}   ⚠️ Errors: ${r.error_count}` + (r.errors.length ? "\n" + r.errors.join("\n") : "");
    loadQbStats();
  }

  // ───────────────────────── SETTINGS
  function openSettings() {
    const sup = VV.micSupport();
    const micTxt = { ok: "✅ चालू", insecure: "🔒 https पेज पर चालू होगा", unsupported: "❌ यह ब्राउज़र सपोर्ट नहीं करता" }[sup];
    const rates = [[0.8, "🐢 धीमा"], [1, "🙂 सामान्य"], [1.2, "🐇 तेज़"]];
    openSheet(`<h3>⚙️ सेटिंग्स</h3>
      <div class="srow"><div>🔊 सवाल अपने-आप सुनाओ<small>Auto-read question & options</small></div><button class="tog ${S.prefs.autoRead ? "on" : ""}" data-p="autoRead" aria-label="auto read"></button></div>
      <div class="srow"><div>🎵 मज़ेदार आवाज़ें<small>Sound effects</small></div><button class="tog ${S.prefs.sound ? "on" : ""}" data-p="sound" aria-label="sound"></button></div>
      <div class="srow" style="flex-wrap:wrap"><div>🗣️ बोलने की गति<small>Speech speed</small></div>
        <div class="seg" id="rateSeg">${rates.map(([v, l]) => `<button data-r="${v}" class="${S.prefs.rate === v ? "sel" : ""}">${l}</button>`).join("")}</div></div>
      <div class="srow"><div>🎤 आवाज़ से जवाब<small>${micTxt}</small></div><button class="btn sky sm" id="voiceTest">🔊 आवाज़ जाँचो</button></div>
      ${S.me ? `<button class="btn coral block" id="logoutBtn" style="margin-top:.9rem">🚪 लॉग आउट — दूसरा बच्चा</button>` : ""}
      <p class="note" style="text-align:center;margin-top:.8rem">VidyaVoice v${esc(S.cfg.version || "4")} · 100% offline · Raspberry Pi</p>`,
    sh => {
      $$(".tog", sh).forEach(t => t.addEventListener("click", () => { const k = t.dataset.p; S.prefs[k] = !S.prefs[k]; t.classList.toggle("on", S.prefs[k]); savePrefs(); SFX.tap(); }));
      $$("#rateSeg button", sh).forEach(b => b.addEventListener("click", () => {
        S.prefs.rate = +b.dataset.r; savePrefs(); $$("#rateSeg button", sh).forEach(x => x.classList.toggle("sel", x === b));
        VV.speak("नमस्ते! मैं इसी गति से बोलूँगा।");
      }));
      $("#voiceTest", sh).addEventListener("click", () => { if (!VV.speak("नमस्ते! मेरी आवाज़ सुनाई दे रही है? Hello!")) toast("🔇 इस फ़ोन में आवाज़ (TTS) नहीं मिली"); });
      const lo = $("#logoutBtn", sh);
      lo && lo.addEventListener("click", async () => { closeSheet(); stopAudio(); await api("/api/logout", {}); showLogin(); });
    });
  }

  // ───────────────────────── events
  function bind() {
    $$(".bnav button").forEach(b => b.addEventListener("click", () => { SFX.tap(); goTab(b.dataset.nav); }));
    $$("[data-back]").forEach(b => b.addEventListener("click", goBack));
    $("#settingsBtn").addEventListener("click", openSettings);
    $("#overlay").addEventListener("click", e => { if (e.target.id === "overlay" || e.target.closest("[data-close]")) closeSheet(); });
    $("#quickBtn").addEventListener("click", startQuick);
    $("#promoTests").addEventListener("click", () => goTab("tests"));
    $("#subjGrid").addEventListener("click", e => { const b = e.target.closest(".subj"); if (b) { SFX.tap(); openSubject(b.dataset.s); } });
    $("#lessonList").addEventListener("click", e => { const b = e.target.closest(".lesson"); if (b) { SFX.tap(); openLesson(b.dataset.l); } });
    $("#subjTestBtn").addEventListener("click", () => startTest(S.subject));
    $("#readLessonBtn").addEventListener("click", readLesson);
    $("#startQuizBtn").addEventListener("click", () => { stopAudio(); setReadBtn(false); startLessonQuiz(); });
    $("#opts").addEventListener("click", e => { const b = e.target.closest(".opt"); if (b && !b.disabled) selectAns(+b.dataset.i, "tap"); });
    $("#listenBtn").addEventListener("click", () => { if ($("#listenBtn").classList.contains("speaking")) { VV.stopSpeaking(); clearReading(); } else readQuestion(); });
    $("#micBtn").addEventListener("click", micTap);
    $("#quitQuiz").addEventListener("click", askQuit);
    $("#fbNext").addEventListener("click", nextQ);
    $("#fbListen").addEventListener("click", () => VV.speak(fbSpeech));
    $("#resHome").addEventListener("click", () => goTab("home"));
    $("#resRetry").addEventListener("click", retry);
    $("#resReviewBtn").addEventListener("click", () => {
      const r = $("#review"), h = r.classList.toggle("hidden");
      $("#resReviewBtn").textContent = h ? "📋 सारे जवाब देखो" : "🙈 जवाब छुपाओ";
      if (!h) r.scrollIntoView({ behavior: "smooth", block: "start" });
    });
    $("#segN").addEventListener("click", e => { const b = e.target.closest("button"); if (b) { S.testN = +b.dataset.n; $$("#segN button").forEach(x => x.classList.toggle("sel", x === b)); } });
    $("#segMin").addEventListener("click", e => { const b = e.target.closest("button"); if (b) { S.testMin = +b.dataset.m; $$("#segMin button").forEach(x => x.classList.toggle("sel", x === b)); } });
    $("#megaBtn").addEventListener("click", () => startTest("all"));
    $("#testGrid").addEventListener("click", e => { const b = e.target.closest(".tcard"); if (b) startTest(b.dataset.t); });
    $("#lbSeg").addEventListener("click", e => { const b = e.target.closest("button"); if (b) { S.lbGrade = b.dataset.g; renderBoard(); } });
    // teacher
    $("#keypad").addEventListener("click", e => { const b = e.target.closest("button"); if (b) { SFX.tap(); pinKey(b.dataset.k); } });
    $("#toStudent").addEventListener("click", showLogin);
    $("#tLogout").addEventListener("click", () => { S.pin = ""; if (S.teacherOnly) showLogin(); else renderTeacherGate(); });
    $$(".t-tab").forEach(t => t.addEventListener("click", () => tTab(t.dataset.tab)));
    $("#qbGrade").addEventListener("change", () => loadChapters("qb"));
    $("#qbSubject").addEventListener("change", () => loadChapters("qb"));
    $("#qbGo").addEventListener("click", () => searchQb(false));
    $("#qbSearch").addEventListener("keydown", e => { if (e.key === "Enter") searchQb(false); });
    $("#qbMore").addEventListener("click", () => { S.qbOffset += 50; searchQb(true); });
    $("#qbList").addEventListener("click", async e => {
      const b = e.target.closest("[data-del]"); if (!b) return;
      if (!confirm("यह सवाल हटाएँ? (#" + b.dataset.del + ")")) return;
      const r = await api("/api/admin/question/" + b.dataset.del, null, "DELETE");
      if (r.ok) { $("#qbi" + b.dataset.del).remove(); toast("🗑️ सवाल हटा दिया"); }
    });
    $("#qbExport").addEventListener("click", () => {
      location.href = `/api/admin/export_csv?pin=${encodeURIComponent(S.pin)}&grade=${$("#qbGrade").value}&subject=${$("#qbSubject").value}`;
    });
    $("#aGrade").addEventListener("change", () => loadChapters("a"));
    $("#aSubject").addEventListener("change", () => loadChapters("a"));
    ["aQ", "aO0", "aO1", "aO2", "aO3"].forEach(i => $("#" + i).addEventListener("input", renderPreview));
    $("#aAns").addEventListener("change", renderPreview);
    $("#aSave").addEventListener("click", saveQuestion);
    $("#csvGo").addEventListener("click", uploadCsv);

    document.addEventListener("keydown", e => {
      if (e.key === "Escape") { if ($("#overlay").classList.contains("show")) closeSheet(); return; }
      if (S.view === "teacher" && !$("#pinCard").classList.contains("hidden")) {
        if (/^\d$/.test(e.key)) pinKey(e.key); else if (e.key === "Backspace") pinKey("⌫"); else if (e.key === "Enter") pinKey("✓");
        return;
      }
      if (S.view !== "quiz" || /INPUT|TEXTAREA|SELECT/.test((e.target.tagName || ""))) return;
      if ($("#overlay").classList.contains("show")) return;
      const k = e.key.toLowerCase();
      const idx = ["1", "2", "3", "4"].indexOf(k) > -1 ? +k - 1 : ["a", "b", "c", "d"].indexOf(k);
      if (idx > -1 && !S.answered) { selectAns(idx, "key"); e.preventDefault(); }
      else if ((k === "enter" || k === "arrowright") && S.answered && $("#fb").classList.contains("show")) { nextQ(); e.preventDefault(); }
      else if (k === " " && !S.answered) { micTap(); e.preventDefault(); }
      else if (k === "r" && !S.answered) readQuestion();
    });
  }

  // ───────────────────────── boot
  async function boot() {
    loadPrefs(); buildLogin(); bind();
    const cfg = await api("/api/config"); if (!cfg.error) S.cfg = cfg;
    const me = await api("/api/me");
    if (me.logged_in) { setMe(me); enterApp(false); } else showLogin();
  }
  // expose a tiny hook for automated UI tests / demos
  window.VVApp = { S, show, goTab, selectAns, setVoice, openSettings, showMicHelp, renderBoard };
  boot();
})();
