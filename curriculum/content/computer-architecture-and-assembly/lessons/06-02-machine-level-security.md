---
title: Machine-level security
module: 6
position: 2
minutes: 30
objectives:
  - Explain how buffer overflows corrupt memory and control flow
  - Describe stack canaries, non-executable memory, ASLR and control-flow protection
  - Check which protections a binary has
  - Write C and assembly that avoid memory-safety bugs
skills: [cpu-architecture, assembly-programming]
sources:
  - title: "CISA: The Case for Memory Safe Roadmaps"
    url: https://www.cisa.gov/resources-tools/resources/case-memory-safe-roadmaps
  - title: "GCC manual: Instrumentation options (-fstack-protector, -fcf-protection)"
    url: https://gcc.gnu.org/onlinedocs/gcc/Instrumentation-Options.html
  - title: "MITRE CWE-787: Out-of-bounds write"
    url: https://cwe.mitre.org/data/definitions/787.html
---

## Why this matters

Memory-safety bugs (writing past a buffer, using freed memory) have for decades been among the most common causes of serious vulnerabilities in software written in C and C++; large vendors have reported that around two-thirds to 70% of their severe security bugs were of this kind. Now that you've seen the stack, return addresses and memory permissions, you can understand why these bugs are so dangerous and how modern defences work. This lesson is about **defence**: recognising and preventing the problems.

## How a stack buffer overflow goes wrong

Remember the stack frame (lesson 4.1): a function's local array sits just below the saved registers and the **return address**. In C:

```c
void greet(const char *name) {
    char buf[16];
    strcpy(buf, name);      /* no length check */
    printf("Hello, %s\n", buf);
}
```

If `name` is longer than 15 characters, `strcpy` keeps writing past the end of `buf`, over other locals, the saved registers and eventually the return address. When `greet` executes `ret`, it jumps to whatever value is now there. Usually that's a crash; in the hands of an attacker who controls the input, it can redirect the program. Similar problems arise from out-of-bounds writes on the heap, use-after-free, and integer overflows in size calculations (lesson 1.2).

## The defences

Modern systems layer several protections:

| Protection | How it works | What it stops |
| --- | --- | --- |
| **Stack canaries** (`-fstack-protector-strong`) | The compiler places a random value between locals and the return address and checks it before `ret` | Detects many stack overwrites and aborts the program |
| **Non-executable memory (NX / DEP)** | Page permissions mark stack and heap as non-executable (lesson 6.1) | Running injected bytes as code |
| **ASLR** | The kernel loads the program, libraries, heap and stack at random addresses each run; PIE makes the executable itself relocatable | Hard-coded addresses in attacks |
| **RELRO** | Makes the dynamic linking tables read-only after start-up | Overwriting function pointers in those tables |
| **Control-flow protection** (Intel CET: shadow stacks and `endbr64` markers; Arm PAC/BTI) | Hardware checks that returns go back to their caller and indirect jumps land on valid targets | Many control-flow hijacking techniques |
| **Fortify source** (`-D_FORTIFY_SOURCE=2` or 3) | Adds bounds checks to calls like `memcpy` and `strcpy` when sizes are known | Some overflows at run time |

Ubuntu and most Linux distributions enable many of these by default; that's where the `endbr64` instructions in lesson 2.1 came from. None is perfect alone: they raise the cost of attacks, and together they stop most simple ones.

## Seeing a canary catch an overflow

```c
// file: overflow.c
#include <stdio.h>
#include <string.h>

void greet(const char *name) {
    char buf[16];
    strcpy(buf, name);                 /* the bug */
    printf("Hello, %s\n", buf);
}

int main(int argc, char **argv) {
    greet(argc > 1 ? argv[1] : "Mati");
    return 0;
}
```

```bash
gcc -O0 -fstack-protector-strong overflow.c -o overflow
./overflow Mati
./overflow AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
```

```text
Hello, Mati
*** stack smashing detected ***: terminated
Aborted
exit status: 134
```

The 40-character input overwrote the canary, so the check before `ret` failed and the C library aborted the program (signal 6, SIGABRT, exit status 134) instead of returning to a corrupted address. The program still crashed: the canary turns silent corruption into a safe stop, it doesn't fix the bug.

## Checking a binary's protections

```bash
readelf -lW ./overflow | grep -E "GNU_STACK|GNU_RELRO"      # stack permissions and RELRO
readelf -h ./overflow | grep Type                           # DYN means PIE
cat /proc/sys/kernel/randomize_va_space                     # 2 = full ASLR
```

```text
GNU_STACK RW 0x10
GNU_RELRO R 0x1
  Type:                              DYN (Position-Independent Executable file)
2
```

`GNU_STACK` with flags `RW` (no `E`) means the stack is not executable; `GNU_RELRO` is present; type `DYN` means a position-independent executable. Tools such as `checksec` summarise all of this.

## Writing safer code

- **Bound every copy:** `snprintf`, `strncpy` with explicit termination, or `memcpy` with checked sizes; never `gets`.
- **Check sizes for overflow** before allocating (`n * size` can wrap).
- **Validate input** at boundaries: lengths, ranges, formats.
- **Compile with warnings and protections:** `-Wall -Wextra -O2 -D_FORTIFY_SOURCE=3 -fstack-protector-strong -fcf-protection` (often defaults), and **test with sanitizers**: `-fsanitize=address,undefined` finds out-of-bounds accesses and undefined behaviour during testing.
- **In assembly**, there are no checks at all: pass and respect lengths, and mark the stack non-executable (lesson 4.2).
- For new projects, consider **memory-safe languages** (such as Rust, Go, Java, C#, Python) where they fit; security agencies such as CISA encourage this.

## Common mistakes

- **Trusting input lengths.**
- **Disabling protections** to "make something work" and shipping it that way.
- **Thinking a canary or ASLR makes a bug harmless**: they're mitigations, not fixes.
- **Ignoring compiler warnings** about format strings and buffer sizes.

## Try it

1. Rewrite `greet` so it can't overflow `buf`, whatever the input.
2. Compile `overflow.c` with `-fsanitize=address -g` and run it with the long input. What does AddressSanitizer report?

Possible answers: 1. `snprintf(buf, sizeof buf, "%s", name);` (it truncates safely), or check `strlen(name) < sizeof buf` before copying and reject longer names. 2. It reports a "stack-buffer-overflow" WRITE, with the line number of the `strcpy` and the variable `buf`, before any damage is done.

## Summary

- Writing past a buffer can overwrite saved registers and return addresses, hijacking control flow.
- Canaries, NX, ASLR/PIE, RELRO, CET/PAC and fortify checks make exploitation much harder.
- Check binaries with `readelf` (or `checksec`); keep protections enabled.
- Prevent bugs: bounded copies, size checks, input validation, sanitizers, and memory-safe languages where possible.

## Key terms

- **Buffer overflow:** Writing beyond the end of a buffer.
- **Stack canary:** A guard value checked before a function returns.
- **NX / DEP:** Marking memory as non-executable.
- **ASLR:** Address space layout randomisation.
- **Control-flow integrity:** Protections ensuring jumps and returns go to valid targets.
- **Sanitizer:** A compiler tool that detects memory and undefined-behaviour errors at run time.
