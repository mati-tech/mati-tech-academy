-- 5: server-side sessions, rate limiting, password resets, quiz time limits enforced by the server

CREATE TABLE sessions (
  id {pk},
  token_hash TEXT NOT NULL UNIQUE,                 -- SHA-256 of the cookie value; the value itself is never stored
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at TEXT NOT NULL,
  last_seen_at TEXT NOT NULL,
  expires_at TEXT NOT NULL,
  ip TEXT NOT NULL DEFAULT '',
  user_agent TEXT NOT NULL DEFAULT '',
  revoked_at TEXT
);
CREATE INDEX ix_sessions_user ON sessions(user_id);

CREATE TABLE auth_events (                         -- failed logins, reset requests, sign-ups: for rate limits
  id {pk},
  kind TEXT NOT NULL,
  key TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE INDEX ix_auth_events ON auth_events(kind, key, created_at);

CREATE TABLE password_resets (
  id {pk},
  token_hash TEXT NOT NULL UNIQUE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at TEXT NOT NULL,
  expires_at TEXT NOT NULL,
  used_at TEXT,
  created_by INTEGER                                -- the admin who made the link, or NULL when the user asked
);
CREATE INDEX ix_resets_user ON password_resets(user_id);

ALTER TABLE quiz_attempts ADD COLUMN timed_out INTEGER NOT NULL DEFAULT 0;
