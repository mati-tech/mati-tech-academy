-- 6: skills, learning paths and path progress (blueprint §6, §7, §10). Additive only.

CREATE TABLE skills (
  id {pk},
  slug TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  division_id INTEGER REFERENCES divisions(id) ON DELETE SET NULL,
  description TEXT NOT NULL DEFAULT '',
  evidence TEXT NOT NULL DEFAULT '',
  managed INTEGER NOT NULL DEFAULT 1,
  source_hash TEXT NOT NULL DEFAULT ''
);

CREATE TABLE course_skills (
  course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  skill_id INTEGER NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
  PRIMARY KEY (course_id, skill_id)
);
CREATE INDEX ix_course_skills_skill ON course_skills(skill_id);

CREATE TABLE lesson_skills (
  lesson_id INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
  skill_id INTEGER NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
  PRIMARY KEY (lesson_id, skill_id)
);
CREATE INDEX ix_lesson_skills_skill ON lesson_skills(skill_id);

CREATE TABLE paths (
  id {pk},
  slug TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  summary TEXT NOT NULL DEFAULT '',
  description TEXT NOT NULL DEFAULT '',
  audience TEXT NOT NULL DEFAULT '',
  outcomes TEXT NOT NULL DEFAULT '[]',
  roles TEXT NOT NULL DEFAULT '[]',
  level TEXT NOT NULL DEFAULT 'beginner',
  position INTEGER NOT NULL DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'published',
  managed INTEGER NOT NULL DEFAULT 1,
  source_hash TEXT NOT NULL DEFAULT ''
);

CREATE TABLE path_steps (
  id {pk},
  path_id INTEGER NOT NULL REFERENCES paths(id) ON DELETE CASCADE,
  position INTEGER NOT NULL DEFAULT 0,
  course_slug TEXT,
  title TEXT NOT NULL DEFAULT '',
  division_id INTEGER REFERENCES divisions(id) ON DELETE SET NULL,
  note TEXT NOT NULL DEFAULT '',
  optional INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX ix_path_steps_path ON path_steps(path_id);
CREATE INDEX ix_path_steps_course ON path_steps(course_slug);

CREATE TABLE path_follows (
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  path_id INTEGER NOT NULL REFERENCES paths(id) ON DELETE CASCADE,
  followed_at TEXT NOT NULL,
  PRIMARY KEY (user_id, path_id)
);
