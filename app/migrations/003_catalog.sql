-- 3: academic taxonomy (divisions) and structured course metadata (blueprint §4, §7).
-- Additive only. "managed" = 1 means the row is owned by the curriculum import and may be
-- refreshed by it; any manual edit sets it to 0 and the import leaves the row alone.

CREATE TABLE divisions (
  id {pk},
  slug TEXT NOT NULL UNIQUE,
  number INTEGER NOT NULL DEFAULT 0,
  name TEXT NOT NULL,
  summary TEXT NOT NULL DEFAULT '',
  topic_groups TEXT NOT NULL DEFAULT '[]',
  safety_note TEXT NOT NULL DEFAULT '',
  managed INTEGER NOT NULL DEFAULT 1,
  source_hash TEXT NOT NULL DEFAULT ''
);

ALTER TABLE subjects ADD COLUMN division_id INTEGER REFERENCES divisions(id) ON DELETE SET NULL;

ALTER TABLE courses ADD COLUMN slug TEXT;
ALTER TABLE courses ADD COLUMN division_id INTEGER REFERENCES divisions(id) ON DELETE SET NULL;
ALTER TABLE courses ADD COLUMN language TEXT NOT NULL DEFAULT 'en';
ALTER TABLE courses ADD COLUMN duration_min_hours INTEGER;
ALTER TABLE courses ADD COLUMN duration_max_hours INTEGER;
ALTER TABLE courses ADD COLUMN outcomes TEXT NOT NULL DEFAULT '[]';
ALTER TABLE courses ADD COLUMN audience TEXT NOT NULL DEFAULT '';
ALTER TABLE courses ADD COLUMN tools TEXT NOT NULL DEFAULT '[]';
ALTER TABLE courses ADD COLUMN sources TEXT NOT NULL DEFAULT '[]';
ALTER TABLE courses ADD COLUMN prerequisite_slugs TEXT NOT NULL DEFAULT '[]';
ALTER TABLE courses ADD COLUMN version INTEGER NOT NULL DEFAULT 1;
ALTER TABLE courses ADD COLUMN managed INTEGER NOT NULL DEFAULT 0;
ALTER TABLE courses ADD COLUMN source_hash TEXT NOT NULL DEFAULT '';

UPDATE courses SET slug = 'course-' || id WHERE slug IS NULL;
UPDATE courses SET status = 'retired' WHERE status = 'archived';

CREATE UNIQUE INDEX ux_courses_slug ON courses(slug);
CREATE INDEX ix_courses_division ON courses(division_id);
CREATE INDEX ix_courses_status ON courses(status);

CREATE TABLE course_tags (
  course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  tag TEXT NOT NULL,
  PRIMARY KEY (course_id, tag)
);
CREATE INDEX ix_course_tags_tag ON course_tags(tag);
