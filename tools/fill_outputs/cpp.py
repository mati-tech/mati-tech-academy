"""Compile and run each ```cpp block that is followed by ```text @@RUN@@; replace with real output."""
import re, subprocess, sys, tempfile, os
pat = re.compile(r"```cpp\n(.*?)```(\s*\n(?:[^\n`]*\n){0,3}?)```text\n@@RUN@@\n```", re.S)
for path in sys.argv[1:]:
    s = open(path).read()
    def sub(m):
        d = tempfile.mkdtemp()
        src = os.path.join(d, "a.cpp"); exe = os.path.join(d, "a")
        open(src, "w").write(m.group(1))
        c = subprocess.run(["g++", "-std=c++20", "-Wall", "-Wextra", "-o", exe, src, "-lm"], capture_output=True, text=True)
        if c.returncode or c.stderr.strip():
            print("COMPILE", path, c.stderr[-800:]); sys.exit(1)
        r = subprocess.run([exe], capture_output=True, text=True, timeout=20)
        return f"```cpp\n{m.group(1)}```{m.group(2)}```text\n{r.stdout.rstrip()}\n```"
    s2 = pat.sub(sub, s)
    assert "@@RUN@@" not in s2, path
    open(path, "w").write(s2); print("ok", path)
