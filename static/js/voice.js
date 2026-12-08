/* ════════════════════════════════════════════════════════════════
   VidyaVoice v4 — Voice engine
   • Speech-to-text answer matching (Hindi / English / Hinglish)
   • Letter answers: "A", "ऑप्शन बी", "तीसरा", "option D"…
   • Text-to-speech with Hindi/English voice auto-pick + read-along highlight
   ════════════════════════════════════════════════════════════════ */
(function (global) {
  "use strict";

  // ── number words ───────────────────────────────────────────────
  const NUM = {
    "शून्य":0,"एक":1,"दो":2,"तीन":3,"चार":4,"पाँच":5,"पांच":5,"छह":6,"छः":6,"छे":6,
    "सात":7,"आठ":8,"नौ":9,"दस":10,"ग्यारह":11,"बारह":12,"तेरह":13,"चौदह":14,
    "पंद्रह":15,"पन्द्रह":15,"सोलह":16,"सत्रह":17,"अठारह":18,"उन्नीस":19,"बीस":20,
    "इक्कीस":21,"बाईस":22,"तेईस":23,"चौबीस":24,"पच्चीस":25,"छब्बीस":26,
    "सत्ताईस":27,"अट्ठाईस":28,"उनतीस":29,"तीस":30,"इकतीस":31,"बत्तीस":32,
    "तैंतीस":33,"चौंतीस":34,"पैंतीस":35,"छत्तीस":36,"सैंतीस":37,"अड़तीस":38,"उनतालीस":39,
    "चालीस":40,"पैंतालीस":45,"पचास":50,"साठ":60,"सत्तर":70,"अस्सी":80,"नब्बे":90,"सौ":100,
    "हज़ार":1000,"हजार":1000,
    "shunya":0,"ek":1,"do":2,"teen":3,"char":4,"chaar":4,"paanch":5,"panch":5,
    "chhe":6,"chhah":6,"saat":7,"aath":8,"nau":9,"das":10,"gyarah":11,"barah":12,
    "terah":13,"chaudah":14,"pandrah":15,"solah":16,"satrah":17,"atharah":18,"unnees":19,
    "bees":20,"tees":30,"chalis":40,"pachas":50,"saath":60,"sattar":70,"assi":80,"nabbe":90,"sau":100,
    "zero":0,"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,
    "ten":10,"eleven":11,"twelve":12,"thirteen":13,"fourteen":14,"fifteen":15,"sixteen":16,
    "seventeen":17,"eighteen":18,"nineteen":19,"twenty":20,"thirty":30,"forty":40,"fifty":50,
    "sixty":60,"seventy":70,"eighty":80,"ninety":90,"hundred":100,"thousand":1000
  };
  const DEV_DIGITS = {"०":"0","१":"1","२":"2","३":"3","४":"4","५":"5","६":"6","७":"7","८":"8","९":"9"};

  function words2num(s) {
    s = (s || "").toLowerCase().trim();
    if (/^\d+$/.test(s)) return parseInt(s, 10);
    if (NUM[s] !== undefined) return NUM[s];
    const parts = s.split(/\s+/);
    let t = 0, cur = 0, f = false;
    for (const p of parts) {
      const n = NUM[p];
      if (n === undefined) continue;
      f = true;
      if (n === 100 || n === 1000) { cur = (cur || 1) * n; if (n === 1000) { t += cur; cur = 0; } }
      else cur += n;
    }
    return f ? t + cur : null;
  }
  function extractNums(s) {
    const set = new Set();
    (s.replace(/,/g, "").match(/\d+(\.\d+)?/g) || []).forEach(n => set.add(parseFloat(n)));
    const ws = s.toLowerCase().split(/\s+/);
    for (let i = 0; i < ws.length; i++) {
      const n = words2num(ws[i]); if (n !== null) set.add(n);
      if (i < ws.length - 1) { const n2 = words2num(ws[i] + " " + ws[i + 1]); if (n2 !== null) set.add(n2); }
    }
    const nf = words2num(s); if (nf !== null) set.add(nf);
    return set;
  }

  // ── equivalences (spoken ↔ option) ─────────────────────────────
  const EQ = [
    ["oxygen","ऑक्सीजन","oksijan","o2","praanvayu","प्राणवायु"],
    ["carbon dioxide","कार्बन डाइऑक्साइड","co2","co₂"],
    ["water","paani","pani","jal","पानी","जल"],
    ["sun","suraj","surya","sooraj","सूरज","सूर्य"],
    ["red","laal","lal","लाल"],["blue","neela","nila","नीला"],["green","hara","hari","हरा","हरी"],
    ["yellow","peela","pila","पीला"],["black","kaala","kala","काला"],["white","safed","सफ़ेद","सफेद"],
    ["orange","narangi","नारंगी"],["purple","baingani","बैंगनी","violet"],["pink","gulabi","गुलाबी"],
    ["yes","haan","हाँ","हां","sahi","सही","correct"],["no","nahi","नहीं","galat","गलत"],
    ["monday","सोमवार","somvar"],["tuesday","मंगलवार","mangalvar"],["wednesday","बुधवार","budhvar"],
    ["thursday","गुरुवार","guruvar"],["friday","शुक्रवार","shukravar"],["saturday","शनिवार","shanivar"],["sunday","रविवार","ravivar"],
    ["ऊपर आसमान में","upar aasman mein","आसमान में","asmaan mein","sky"],
    ["वाष्पीकरण","vaashpikaran","evaporation"],["संघनन","sanghanan","condensation"],
  ];
  const LETTERS = [
    ["a","ए","ऐ","ay","ey","eh","पहला","पहले","पहला वाला","first","pehla","1st","नंबर एक","number one"],
    ["b","बी","bee","be","दूसरा","दूसरे","second","dusra","doosra","2nd","नंबर दो","number two"],
    ["c","सी","see","sea","si","तीसरा","तीसरे","third","teesra","3rd","नंबर तीन","number three"],
    ["d","डी","dee","di","the","चौथा","चौथे","fourth","chautha","4th","नंबर चार","number four"],
  ];
  const LETTER_PREFIX = /^(option|ऑप्शन|आप्शन|विकल्प|answer|आंसर|जवाब|उत्तर|मेरा जवाब|my answer is|answer is)\s+/;
  const LETTER_SUFFIX = /\s+(वाला|वाली|है|hai|wala)$/;

  function stripEmoji(s) {
    try { return s.replace(/\p{Extended_Pictographic}|\uFE0F|\u200D/gu, ""); } catch (_) { return s; }
  }
  function norm(s) {
    s = stripEmoji(String(s || "")).toLowerCase();
    s = s.replace(/[०-९]/g, d => DEV_DIGITS[d]);
    s = s.replace(/\u093C/g, "")            // nukta: ज़ → ज
         .replace(/\u0901/g, "\u0902")      // chandrabindu → anusvara
         .replace(/[।,.!?\-–—'"“”‘’()\[\]:;]/g, " ")
         .replace(/\s+/g, " ").trim();
    return s;
  }
  // "दिल (हृदय)" → ["दिल (हृदय)","दिल","हृदय"], "100 / 112" → [..,"100","112"]
  function optionForms(opt) {
    const raw = String(opt || "");
    const out = new Set([raw]);
    const noParen = raw.replace(/\([^)]*\)/g, " ");
    out.add(noParen);
    (raw.match(/\(([^)]*)\)/g) || []).forEach(m => out.add(m.slice(1, -1)));
    raw.split(/\s*\/\s*/).forEach(p => out.add(p));
    noParen.split(/\s*\/\s*/).forEach(p => out.add(p));
    return [...out].map(norm).filter(Boolean);
  }
  function lev(a, b) {
    const m = a.length, n = b.length;
    if (!m) return n; if (!n) return m;
    let prev = Array.from({ length: n + 1 }, (_, j) => j);
    for (let i = 1; i <= m; i++) {
      const cur = [i];
      for (let j = 1; j <= n; j++)
        cur[j] = a[i - 1] === b[j - 1] ? prev[j - 1] : 1 + Math.min(prev[j], cur[j - 1], prev[j - 1]);
      prev = cur;
    }
    return prev[n];
  }
  function scoreOne(sp, op) {
    if (!sp || !op) return 0;
    if (sp === op) return 100;
    const opNums = extractNums(op), spNums = extractNums(sp);
    if (opNums.size && spNums.size) {
      let hit = 0;
      for (const n of opNums) if (spNums.has(n)) hit++;
      if (hit && hit === opNums.size) return /^[\d\s.]+$/.test(op) ? 100 : 92;
      if (hit) return 60 + Math.round(20 * hit / opNums.size);
    }
    for (const group of EQ) {
      const g = group.map(norm);
      const spIn = g.some(f => sp === f || (f.length > 2 && sp.includes(f)));
      const opIn = g.some(f => op === f || (f.length > 2 && op.includes(f)));
      if (spIn && opIn) return g.includes(sp) && g.includes(op) ? 95 : 85;
    }
    if (sp.length >= 3 && op.length >= 3) {
      if (sp.includes(op) && op.length >= Math.ceil(sp.length * 0.4)) return 80;
      if (op.includes(sp) && sp.length >= Math.ceil(op.length * 0.5)) return 75;
    }
    const maxD = op.length <= 3 ? 1 : op.length <= 6 ? 2 : 3;
    const d = lev(sp, op);
    if (d <= maxD) return 72 - d * 8;
    const spW = sp.split(" "), opW = op.split(" ");
    if (opW.length >= 2) {
      const hit = opW.filter(o => spW.some(w => w === o || (o.length > 3 && lev(w, o) <= 1))).length;
      if (hit >= Math.ceil(opW.length * 0.65)) return 62;
    }
    return 0;
  }
  function letterIndex(t) {
    let s = norm(t).replace(LETTER_PREFIX, "").replace(LETTER_SUFFIX, "").trim();
    for (let i = 0; i < 4; i++) if (LETTERS[i].some(x => norm(x) === s)) return i;
    return -1;
  }
  /** transcripts: array of alternatives; options: array of 4 strings → {idx, score, heard, how} */
  function matchAnswer(transcripts, options) {
    let best = { idx: -1, score: 0, heard: transcripts[0] || "", how: "" };
    const forms = options.map(optionForms);
    for (const t of transcripts) {
      const sp = norm(t);
      forms.forEach((fs, i) => {
        for (const f of fs) {
          const sc = scoreOne(sp, f);
          if (sc > best.score) best = { idx: i, score: sc, heard: t, how: "text" };
        }
      });
    }
    if (best.score >= 95) return best;
    for (const t of transcripts) {
      const li = letterIndex(t);
      if (li !== -1) return { idx: li, score: 90, heard: t, how: "letter" };
    }
    if (best.score >= 60) return best;
    return { idx: -1, score: best.score, heard: best.heard, how: "" };
  }

  // ── speech recognition ─────────────────────────────────────────
  const SR = global.SpeechRecognition || global.webkitSpeechRecognition;
  let recog = null;
  function micSupport() {
    if (!SR) return "unsupported";
    const h = location.hostname;
    if (!global.isSecureContext && h !== "localhost" && h !== "127.0.0.1") return "insecure";
    return "ok";
  }
  /** listen({lang, onState(state, text), onFinal(alternatives[])}) */
  function listen(opts) {
    stopListening();
    if (micSupport() !== "ok") { opts.onState && opts.onState("unavailable", micSupport()); return false; }
    recog = new SR();
    recog.lang = opts.lang || "hi-IN";
    recog.continuous = false;
    recog.interimResults = true;
    recog.maxAlternatives = 8;
    let fired = false;
    recog.onstart = () => opts.onState && opts.onState("listening");
    recog.onresult = e => {
      const res = e.results[e.results.length - 1];
      const top = res[0].transcript;
      opts.onState && opts.onState("heard", top);
      if (res.isFinal && !fired) {
        fired = true;
        const alts = [];
        for (let i = 0; i < res.length; i++) alts.push(res[i].transcript);
        extractNums(top).forEach(n => alts.push(String(n)));
        opts.onFinal && opts.onFinal(alts);
      }
    };
    recog.onerror = e => opts.onState && opts.onState("error", e.error);
    recog.onend = () => { if (!fired) opts.onState && opts.onState("end"); recog = null; };
    try { recog.start(); } catch (_) { opts.onState && opts.onState("error", "start"); return false; }
    return true;
  }
  function stopListening() {
    try { if (recog) { recog.onend = null; recog.abort(); } } catch (_) {}
    recog = null;
  }

  // ── text to speech ─────────────────────────────────────────────
  const TTS = { voices: [], hi: null, en: null, rate: 1, enabled: true, queueId: 0 };
  function pickVoices() {
    if (!global.speechSynthesis) return;
    const v = speechSynthesis.getVoices();
    TTS.voices = v;
    TTS.hi = v.find(x => x.lang === "hi-IN") || v.find(x => /^hi/i.test(x.lang)) || null;
    TTS.en = v.find(x => x.lang === "en-IN") || v.find(x => /^en[-_]GB/i.test(x.lang)) || v.find(x => /^en/i.test(x.lang)) || null;
  }
  if (global.speechSynthesis) {
    pickVoices();
    if (speechSynthesis.onvoiceschanged !== undefined) speechSynthesis.onvoiceschanged = pickVoices;
  }
  function isEnglish(text) {
    const dev = (text.match(/[\u0900-\u097F]/g) || []).length;
    const lat = (text.match(/[A-Za-z]/g) || []).length;
    return lat > dev * 2 && lat > 2;
  }
  /** make maths / symbols sound natural */
  function speechify(text, en) {
    let s = stripEmoji(String(text || ""));
    const H = en
      ? { x: " times ", d: " divided by ", p: " plus ", m: " minus ", eq: " equals ", q: " what", blank: " blank ", deg: " degree Celsius", is: " is to ", as: ", as " }
      : { x: " गुणा ", d: " भाग ", p: " प्लस ", m: " माइनस ", eq: " बराबर ", q: " कितना", blank: " खाली जगह ", deg: " डिग्री सेल्सियस", is: " और ", as: ", वैसे ही " };
    s = s.replace(/°C/g, H.deg)
         .replace(/_{2,}/g, H.blank)
         .replace(/\s*::\s*/g, H.as)
         .replace(/(\S)\s:\s(\S)/g, "$1" + H.is + "$2")
         .replace(/\s*×\s*/g, H.x).replace(/\s*÷\s*/g, H.d)
         .replace(/(\d)\s*\+\s*(\d)/g, "$1" + H.p + "$2")
         .replace(/(\d)\s*[−-]\s*(\d)/g, "$1" + H.m + "$2")
         .replace(/=\s*\?/g, H.eq + H.q + "?")
         .replace(/\s*=\s*/g, H.eq)
         .replace(/→/g, ", ")
         .replace(/\n+/g, ". ")
         .replace(/\s+/g, " ").trim();
    return s;
  }
  function stopSpeaking() {
    TTS.queueId++;
    try { global.speechSynthesis && speechSynthesis.cancel(); } catch (_) {}
  }
  /**
   * speak(parts, {onStart(i), onDone()}) — parts: string or [{text, el}] spoken one after another.
   * Returns false if speech is not available.
   */
  function speak(parts, cb) {
    cb = cb || {};
    if (!global.speechSynthesis || !TTS.enabled) { cb.onDone && cb.onDone(); return false; }
    if (!TTS.voices.length) pickVoices();
    stopSpeaking();
    const id = TTS.queueId;
    const list = (Array.isArray(parts) ? parts : [{ text: parts }]).filter(p => p && p.text);
    let i = 0;
    const next = () => {
      if (id !== TTS.queueId) return;
      if (i >= list.length) { cb.onDone && cb.onDone(); return; }
      const p = list[i];
      const en = p.lang ? p.lang.startsWith("en") : isEnglish(p.text);
      const u = new SpeechSynthesisUtterance(speechify(p.text, en));
      const voice = en ? (TTS.en || TTS.hi) : (TTS.hi || TTS.en);
      if (voice) u.voice = voice;
      u.lang = voice ? voice.lang : (en ? "en-IN" : "hi-IN");
      u.rate = 0.9 * TTS.rate; u.pitch = 1.08; u.volume = 1;
      const idx = i;
      u.onstart = () => { if (id === TTS.queueId) cb.onStart && cb.onStart(idx, p); };
      u.onend = () => { i++; next(); };
      u.onerror = () => { i++; next(); };
      speechSynthesis.speak(u);
    };
    // Chrome sometimes needs a tick after cancel()
    setTimeout(next, 60);
    return true;
  }

  global.VV = Object.assign(global.VV || {}, {
    matchAnswer, letterIndex, extractNums, words2num, norm, optionForms,
    micSupport, listen, stopListening,
    speak, stopSpeaking, speechify, isEnglish, TTS
  });
})(window);
