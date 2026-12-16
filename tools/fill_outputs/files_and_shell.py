"""For each lesson: write every code block whose first line (or second, after a shebang) names a file
(; file: x.asm  //  file: x.c  # file: x.sh) into a temp dir, then replace each ```text block containing
@@RUN:<shell command>@@ with the command's output (run in that dir)."""
import os
import re
import subprocess
import sys
import tempfile

for path in sys.argv[1:]:
    s = open(path).read()
    d = tempfile.mkdtemp()
    for lang, body in re.findall(r"```(\w+)\n(.*?)```", s, re.S):
        m = re.match(r"(?:#![^\n]*\n)?\s*(?:;|//|#)\s*file:\s*(\S+)", body)
        if m:
            target = os.path.join(d, m.group(1))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            open(target, "w").write(body)
            os.chmod(target, 0o755)

    def sub(m):
        cmd = m.group(1)
        r = subprocess.run(["bash", "-c", cmd], cwd=d, capture_output=True, text=True, timeout=60)
        out = (r.stdout + r.stderr).rstrip()
        if r.returncode != 0:
            print("FAILED", path, cmd, out[-600:])
            sys.exit(1)
        return "```text\n" + out + "\n```"

    s2 = re.sub(r"```text\n@@RUN:(.*?)@@\n```", sub, s)
    open(path, "w").write(s2)
    print("ok", path, d)
