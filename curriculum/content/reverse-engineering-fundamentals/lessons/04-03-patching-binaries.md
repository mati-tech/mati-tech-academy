---
title: Patching binaries
module: 4
position: 3
minutes: 30
objectives:
  - Patch instructions in a binary you own
  - Use LD_PRELOAD to intercept functions
  - Verify patches safely
skills: [binary-dynamic-analysis]
sources:
  - title: "Linux man pages: ld.so(8) — LD_PRELOAD"
    url: https://man7.org/linux/man-pages/man8/ld.so.8.html
  - title: "Intel SDM: Jcc and NOP instruction encodings"
    url: https://www.felixcloutier.com/x86/jcc
  - title: "LIEF: library to instrument executable formats"
    url: https://lief.re/
---

## Why this matters

Sometimes you need to change a program's behaviour without its source: skip a check to reach deeper code during analysis, disable an anti-debugging trick, fix a bug in an abandoned tool you depend on, or test how software behaves at a future date. **Patching** changes the bytes on disk; **interposition** changes behaviour at runtime without touching the file.

Only patch software you own or are authorised to modify; bypassing licence checks or DRM in software you don't own can break licences and laws (lesson 1.1). Here we patch our own practice program.

## Patching an instruction

In the crackme the final decision is `cmp edx,0x7b` followed by `jne fail`. In machine code a short `jne` is two bytes: `75` plus a signed 8-bit offset. Replacing those two bytes with two `nop`s (`90 90`) makes the program fall through to the success path whenever the length and letter checks pass.

```c
// file: crackme.c
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

static int check(const char *key) {
    if (strlen(key) != 8) return 0;
    unsigned sum = 0;
    for (int i = 0; i < 8; i++) {
        if (key[i] < 'A' || key[i] > 'Z') return 0;
        sum = sum * 31 + (unsigned)key[i];
    }
    return sum % 977 == 123;
}

int main(int argc, char **argv) {
    if (argc != 2) { fprintf(stderr, "usage: %s LICENSE-KEY\n", argv[0]); return 2; }
    if (check(argv[1])) { puts("Licence accepted. Welcome to MatiCalc Pro!"); return 0; }
    puts("Invalid licence key.");
    return 1;
}
```

A small patcher that searches for the exact byte pattern (safer than hard-coding offsets, and it refuses to patch if the pattern isn't unique):

```python
# file: patch.py
import sys, hashlib

src, dst = sys.argv[1], sys.argv[2]
data = bytearray(open(src, "rb").read())
pattern = bytes.fromhex("83 fa 7b 75")            # cmp edx,0x7b ; jne rel8
hits = [i for i in range(len(data)) if data[i:i + 4] == pattern]
if len(hits) != 1:
    sys.exit(f"expected exactly one match, found {len(hits)}")
off = hits[0] + 3
print(f"patching file offset {off:#x}: {data[off:off + 2].hex(' ')} -> 90 90")
data[off:off + 2] = b"\x90\x90"
open(dst, "wb").write(data)
print("sha256 before", hashlib.sha256(open(src, "rb").read()).hexdigest()[:16])
print("sha256 after ", hashlib.sha256(data).hexdigest()[:16])
```

```text
patching file offset 0x11ae: 75 3a -> 90 90
sha256 before 56c000d197cd651f
sha256 after  a35dfb3195be4971
--- original:
Invalid licence key.
--- patched:
Licence accepted. Welcome to MatiCalc Pro!
Invalid licence key.
    11ab:	cmp    edx,0x7b
    11ae:	nop
    11af:	nop
    11b0:	lea    rdi,[rip+0xe79]        # 2030 <__cxa_finalize@plt+0xfd0>
```

The patched program accepts any eight uppercase letters (the other checks still apply, so `abc` is rejected), and the disassembly confirms the `nop`s. Patching rules:

- Keep instruction **lengths** the same, or fill the rest with `nop`s; overwriting part of the next instruction corrupts everything after it.
- Jumps use **relative** offsets: changing `jne` to `jmp` (`eb`) or `je` (`74`) keeps the offset.
- Code signing breaks: signed Windows, macOS, iOS and Android binaries must be re-signed (only possible for software you control).
- Record hashes and keep the original.

Tools: Ghidra and IDA can patch and export; radare2/rizin (`wx`), LIEF (programmatic editing of ELF/PE/Mach-O), and hex editors.

## Interposition with LD_PRELOAD

The dynamic linker loads libraries listed in `LD_PRELOAD` first, so their functions take priority. A trial-period program checks the date with `time()`:

```c
// file: trial.c
#include <stdio.h>
#include <time.h>

int main(void) {
    time_t now = time(NULL), expires = 1798761600;     /* 2027-01-01 00:00 UTC */
    printf(now < expires ? "trial active\n" : "trial expired\n");
    return 0;
}
```

To test how it behaves after expiry without changing the system clock, we interpose `time`:

```c
// file: faketime.c
#include <time.h>
#include <stdlib.h>

time_t time(time_t *t) {
    const char *s = getenv("FAKE_TIME");
    time_t v = s ? (time_t)atoll(s) : 0;
    if (t) *t = v;
    return v;
}
```

```text
trial active
trial expired
trial active
```

The first run uses the real clock (this output was generated in December 2026), the second pretends to be January 2027 and the third November 2023. The same technique (the real `libfaketime` tool works this way) is used to log calls, inject faults (make `malloc` fail), or stub out network functions during analysis. It only affects dynamically linked calls; set-uid programs ignore `LD_PRELOAD`. On Windows, DLL injection and API hooking (Detours) serve the same purpose.

## Verifying patches

- Test the patched program on the paths you changed **and** on normal paths.
- Compare disassembly before and after (`objdump` diff, BinDiff).
- Keep patches in a script so they can be reapplied to new versions and reviewed.

## Common mistakes

- **Changing instruction lengths** and corrupting following code.
- **Hard-coding offsets** that differ between builds.
- **Patching the wrong branch** without confirming in a debugger first.
- **Forgetting code signatures and integrity checks** (some programs checksum themselves).

## Try it

A program you maintain (but whose source was lost) crashes because it calls `exit(1)` when an optional plug-in directory is missing. How would you find and neutralise this, safely?

Possible answer: trace with `strace -f` to see the failed `openat` on the plug-in directory followed by `exit_group(1)`; find the code using the directory string's cross-references in Ghidra; confirm the branch in GDB; then either patch the conditional jump (same length) to skip the exit path, or, less invasively, create the directory or interpose `opendir` with LD_PRELOAD. Keep the original, script the patch, record hashes, and test both with and without the directory.

## Summary

- Patch instructions by replacing bytes with same-length alternatives (nops, inverted or unconditional jumps), located by unique patterns and verified by disassembly and tests.
- LD_PRELOAD interposes shared-library functions at runtime without modifying files.
- Patch only software you're allowed to modify, keep originals and hashes, and script patches for review.

## Key terms

- **Patch:** A modification to a binary's bytes.
- **NOP:** An instruction that does nothing (`0x90` on x86).
- **Relative jump:** A jump encoded as an offset from the next instruction.
- **LD_PRELOAD:** A Linux mechanism to load a library before others, overriding functions.
- **Interposition:** Replacing a library function at runtime.
