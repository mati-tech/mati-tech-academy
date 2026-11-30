-- 4: when the curriculum import last rebuilt a course's lessons. If courses.updated_at is later,
-- someone edited the course in the app and the import must not replace its lessons. Additive only.
ALTER TABLE courses ADD COLUMN imported_at TEXT;
