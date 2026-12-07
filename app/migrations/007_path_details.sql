-- 7: path grouping and details from blueprint §6 (area, entry requirements, related paths, featured). Additive only.
ALTER TABLE paths ADD COLUMN area TEXT NOT NULL DEFAULT '';
ALTER TABLE paths ADD COLUMN entry TEXT NOT NULL DEFAULT '';
ALTER TABLE paths ADD COLUMN related TEXT NOT NULL DEFAULT '[]';
ALTER TABLE paths ADD COLUMN featured INTEGER NOT NULL DEFAULT 0;
