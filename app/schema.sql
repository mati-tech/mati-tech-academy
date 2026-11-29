-- mati-tech Academy schema. {pk} becomes the right auto-id type for SQLite or PostgreSQL.
-- Times are ISO-8601 UTC strings; JSON is stored as text. Booleans are 0/1 integers.

CREATE TABLE users (
  id {pk},
  email TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'student',          -- admin | teacher | student
  bio TEXT NOT NULL DEFAULT '',
  is_active INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL
);

CREATE TABLE subjects (
  id {pk},
  name TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  color TEXT NOT NULL DEFAULT '#1C64D9',
  position INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE courses (
  id {pk},
  subject_id INTEGER REFERENCES subjects(id) ON DELETE SET NULL,
  title TEXT NOT NULL,
  summary TEXT NOT NULL DEFAULT '',
  description TEXT NOT NULL DEFAULT '',
  level TEXT NOT NULL DEFAULT 'beginner',        -- beginner | intermediate | advanced
  status TEXT NOT NULL DEFAULT 'draft',          -- draft | published | archived
  created_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE course_staff (
  course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  role TEXT NOT NULL DEFAULT 'teacher',          -- owner | teacher | assistant
  PRIMARY KEY (course_id, user_id)
);

CREATE TABLE enrollments (
  course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  enrolled_at TEXT NOT NULL,
  PRIMARY KEY (course_id, user_id)
);

CREATE TABLE sections (
  id {pk},
  course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  position INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE lessons (
  id {pk},
  course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  section_id INTEGER NOT NULL REFERENCES sections(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  position INTEGER NOT NULL DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'draft',          -- draft | published
  is_preview INTEGER NOT NULL DEFAULT 0,         -- 1 = visible without enrolling
  minutes INTEGER NOT NULL DEFAULT 10,
  updated_at TEXT NOT NULL
);

CREATE TABLE blocks (
  id {pk},
  lesson_id INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
  type TEXT NOT NULL,
  data TEXT NOT NULL DEFAULT '{}',
  position INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE quizzes (
  id {pk},
  course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  title TEXT NOT NULL DEFAULT 'Quiz',
  description TEXT NOT NULL DEFAULT '',
  pass_percent INTEGER NOT NULL DEFAULT 70,
  max_attempts INTEGER NOT NULL DEFAULT 0,       -- 0 = unlimited
  time_limit_min INTEGER NOT NULL DEFAULT 0,     -- 0 = no limit
  shuffle INTEGER NOT NULL DEFAULT 0,
  show_answers INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE questions (
  id {pk},
  quiz_id INTEGER NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
  type TEXT NOT NULL,                            -- single | multiple | truefalse | short
  prompt TEXT NOT NULL DEFAULT '',
  options TEXT NOT NULL DEFAULT '[]',
  answer TEXT NOT NULL DEFAULT 'null',
  explanation TEXT NOT NULL DEFAULT '',
  points INTEGER NOT NULL DEFAULT 1,
  position INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE quiz_attempts (
  id {pk},
  quiz_id INTEGER NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  started_at TEXT NOT NULL,
  submitted_at TEXT,
  question_order TEXT NOT NULL DEFAULT '[]',
  answers TEXT NOT NULL DEFAULT '{}',
  score INTEGER NOT NULL DEFAULT 0,
  max_score INTEGER NOT NULL DEFAULT 0,
  passed INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE assignments (
  id {pk},
  course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  title TEXT NOT NULL DEFAULT 'Homework',
  instructions TEXT NOT NULL DEFAULT '',
  due_at TEXT,
  max_points INTEGER NOT NULL DEFAULT 10,
  allow_text INTEGER NOT NULL DEFAULT 1,
  allow_files INTEGER NOT NULL DEFAULT 1,
  allow_link INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE submissions (
  id {pk},
  assignment_id INTEGER NOT NULL REFERENCES assignments(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  text TEXT NOT NULL DEFAULT '',
  link TEXT NOT NULL DEFAULT '',
  files TEXT NOT NULL DEFAULT '[]',
  status TEXT NOT NULL DEFAULT 'submitted',      -- submitted | returned | graded
  grade INTEGER,
  feedback TEXT NOT NULL DEFAULT '',
  submitted_at TEXT NOT NULL,
  graded_at TEXT,
  graded_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
  UNIQUE (assignment_id, user_id)
);

CREATE TABLE lesson_progress (
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  lesson_id INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
  completed_at TEXT NOT NULL,
  PRIMARY KEY (user_id, lesson_id)
);

CREATE TABLE announcements (
  id {pk},
  course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  author_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
  title TEXT NOT NULL,
  body TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL
);

CREATE TABLE comments (
  id {pk},
  lesson_id INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
  user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
  parent_id INTEGER REFERENCES comments(id) ON DELETE CASCADE,
  body TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE files (
  id {pk},
  owner_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
  course_id INTEGER REFERENCES courses(id) ON DELETE CASCADE,
  scope TEXT NOT NULL DEFAULT 'course',          -- course (lesson materials) | submission (private homework)
  name TEXT NOT NULL,
  stored_name TEXT NOT NULL,
  mime TEXT NOT NULL DEFAULT 'application/octet-stream',
  size INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL
);

CREATE INDEX ix_lessons_course ON lessons(course_id);
CREATE INDEX ix_blocks_lesson ON blocks(lesson_id);
CREATE INDEX ix_questions_quiz ON questions(quiz_id);
CREATE INDEX ix_attempts_user ON quiz_attempts(user_id, quiz_id);
CREATE INDEX ix_submissions_assignment ON submissions(assignment_id);
CREATE INDEX ix_comments_lesson ON comments(lesson_id);
CREATE INDEX ix_enrollments_user ON enrollments(user_id);
