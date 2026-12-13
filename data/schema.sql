CREATE TABLE IF NOT EXISTS submissions (
 id INTEGER PRIMARY KEY,
 kind TEXT NOT NULL CHECK(kind IN ('report','feedback')),
 content TEXT NOT NULL,
 created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','approved','rejected')),
 fingerprint TEXT NOT NULL UNIQUE
);
CREATE INDEX IF NOT EXISTS queue ON submissions(status,kind,id);
