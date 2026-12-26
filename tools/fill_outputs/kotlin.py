"""Compile and run each ```kotlin block in a lesson whose next block is ```text containing @@RUN@@, and replace it with real output.

Kotlin blocks without a following @@RUN@@ block (for example Android-only snippets) are left alone.
Uses the Kotlin compiler bundled with Gradle (set KOTLIN_LIB to the folder holding the jars).
"""
import glob, os, re, subprocess, sys, tempfile

LIB = os.environ.get("KOTLIN_LIB") or sorted(glob.glob("/opt/gradle-*/lib"))[-1]
STDLIB = sorted(glob.glob(f"{LIB}/kotlin-stdlib-[0-9]*.jar"))[-1]
EXTRA = sorted(glob.glob(f"{LIB}/kotlinx-coroutines-core-jvm-*.jar")) + sorted(glob.glob(f"{LIB}/junit-4*.jar")) + sorted(glob.glob(f"{LIB}/hamcrest-core-*.jar"))
CP = ":".join([STDLIB, *EXTRA])


def run(code):
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "Main.kt")
        open(src, "w").write(code)
        c = subprocess.run(["java", "-cp", f"{LIB}/*", "org.jetbrains.kotlin.cli.jvm.K2JVMCompiler", src, "-d", d,
                            "-classpath", CP, "-no-stdlib", "-jvm-target", "17", "-nowarn"],
                           capture_output=True, text=True, timeout=180)
        if c.returncode:
            return None, c.stderr
        r = subprocess.run(["java", "-cp", f"{d}:{CP}", "MainKt"], capture_output=True, text=True, timeout=60)
        if r.returncode:
            return None, r.stderr
        return r.stdout, ""


for path in sys.argv[1:]:
    s = open(path).read()
    pat = re.compile(r"```kotlin\n((?:(?!```).)*?)```(\s*\n(?:[^\n`]*\n){0,3}?)```text\n@@RUN@@\n```", re.S)

    def sub(m):
        out, err = run(m.group(1))
        if out is None:
            err = "\n".join(l for l in err.splitlines() if "JAVA_TOOL_OPTIONS" not in l and "_JAVA_OPTIONS" not in l)
            print("ERROR in", path, err[-800:])
            sys.exit(1)
        return f"```kotlin\n{m.group(1)}```{m.group(2)}```text\n{out.rstrip()}\n```"

    s2 = pat.sub(sub, s)
    assert "@@RUN@@" not in s2 or "```python" in s2, path
    open(path, "w").write(s2)
    print("ok", path)
