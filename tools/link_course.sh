#!/usr/bin/env bash
# Usage: tools/link_course.sh <path-key> <course-slug> <test-var>
# Adds a built course to tools/make_paths.py EXISTING, regenerates paths and the to-build list,
# and adds the standard 18-lesson test block to tests/test_curriculum.py.
set -euo pipefail
key="$1"; slug="$2"; var="$3"
python3 - "$key" "$slug" "$var" <<'PY'
import re, sys
key, slug, var = sys.argv[1:]
p = "tools/make_paths.py"; s = open(p).read()
m = re.search(r'EXISTING = \{(.*?)\n\}', s, re.S)
assert m and f'"{key}":' not in m.group(1), "key already in EXISTING or EXISTING not found"
s = s[:m.end(1)] + f'\n    "{key}": "{slug}",' + s[m.end(1):]
open(p, "w").write(s)
t = "tests/test_curriculum.py"; s = open(t).read()
anchor = s.rfind("if l.practice) == 6\n")
assert anchor > 0
end = anchor + len("if l.practice) == 6\n")
block = (f'    {var} = contents["{slug}"]\n'
         f'    assert len({var}.lessons) == 18 and all(l.quiz for l in {var}.lessons) and {var}.capstone\n'
         f'    assert sum(1 for l in {var}.lessons if l.practice) == 6\n')
s = s[:end] + block + s[end:]
open(t, "w").write(s)
PY
python3 tools/make_paths.py > /dev/null
python3 tools/courses_to_build.py
grep -c "\"$slug\"" curriculum/paths.json
