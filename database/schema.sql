-- ============================================================
-- VidyaVoice — Question Bank schema (SQLite, 100% open source)
-- File: data/question_bank.db
-- ============================================================
PRAGMA journal_mode = WAL;

CREATE TABLE IF NOT EXISTS subjects (
    key      TEXT PRIMARY KEY,          -- ganit / vigyan / hindi / english / tark / gatividhi
    name     TEXT NOT NULL,
    name_en  TEXT,
    icon     TEXT,
    color    TEXT,
    sort     INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS chapters (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    class_grade  INTEGER NOT NULL,       -- 1..6
    subject_key  TEXT NOT NULL REFERENCES subjects(key),
    chapter_key  TEXT NOT NULL,          -- e.g. c3_add, e2_opposites, a4_time
    title        TEXT NOT NULL,
    level        INTEGER DEFAULT 1,
    content      TEXT DEFAULT '',
    visual       TEXT DEFAULT '',
    q_count      INTEGER DEFAULT 0,      -- cached number of active questions
    UNIQUE(class_grade, subject_key, chapter_key)
);

CREATE TABLE IF NOT EXISTS questions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    chapter_id  INTEGER NOT NULL REFERENCES chapters(id),
    q           TEXT NOT NULL,
    options_json TEXT NOT NULL,          -- JSON list of 4 options
    answer      INTEGER NOT NULL,        -- index (0..3) of the correct option
    hint        TEXT DEFAULT '',
    spoken_q    TEXT DEFAULT '',
    difficulty  INTEGER DEFAULT 1,       -- 1 easy, 2 medium, 3 hard
    qhash       TEXT NOT NULL,           -- de-duplication key inside a chapter
    source      TEXT DEFAULT 'auto',     -- auto / teacher / legacy / csv
    active      INTEGER DEFAULT 1,       -- 0 = hidden (soft delete)
    created_at  TEXT DEFAULT (datetime('now','localtime')),
    UNIQUE(chapter_id, qhash)
);

CREATE INDEX IF NOT EXISTS idx_q_chapter      ON questions(chapter_id, id);
CREATE INDEX IF NOT EXISTS idx_q_chapter_diff ON questions(chapter_id, difficulty, id);
CREATE INDEX IF NOT EXISTS idx_ch_grade       ON chapters(class_grade, subject_key);
