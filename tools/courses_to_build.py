"""Writes docs/COURSES_TO_BUILD.md from curriculum/paths.json (run from the repo root).

Every path step that has a "title" instead of a "course" is a course not built yet. Courses are
ordered by how many paths require them, then by how many list them as optional.
"""
import json
from collections import defaultdict

paths = json.load(open("curriculum/paths.json"))["paths"]
need = defaultdict(lambda: {"req": 0, "opt": 0, "division": ""})
built = set()
for p in paths:
    for s in p["steps"]:
        if "course" in s:
            built.add(s["course"])
            continue
        n = need[s["title"]]
        n["opt" if s.get("optional") else "req"] += 1
        n["division"] = s.get("division", "")

rows = sorted(need.items(), key=lambda kv: (-kv[1]["req"], -kv[1]["opt"], kv[0]))
lines = ["# Courses still to build", "",
         f"{len(built)} courses are built; {len(rows)} more are planned. Ordered by how many career paths need each course",
         "(required, then optional). Regenerate with `python tools/courses_to_build.py` after `python tools/make_paths.py`.",
         "Use docs/AI_COURSE_BRIEF.md and docs/CONTENT_FORMAT.md for each course.", "",
         "| # | Course | Paths (required) | Paths (optional) | Division |", "| --- | --- | --- | --- | --- |"]
for i, (title, n) in enumerate(rows, 1):
    lines.append(f"| {i} | {title} | {n['req']} | {n['opt']} | {n['division']} |")
open("docs/COURSES_TO_BUILD.md", "w").write("\n".join(lines) + "\n")
print(len(built), "built,", len(rows), "planned")
