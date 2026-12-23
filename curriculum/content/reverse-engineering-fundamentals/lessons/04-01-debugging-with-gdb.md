---
title: Debugging with GDB
module: 4
position: 1
minutes: 35
objectives:
  - Set breakpoints and inspect registers and memory
  - Step through unknown code
  - Script GDB for repetitive tasks
skills: [binary-dynamic-analysis]
sources:
  - title: "GDB documentation"
    url: https://sourceware.org/gdb/documentation/
  - title: "GEF (GDB Enhanced Features)"
    url: https://github.com/hugsy/gef
  - title: "pwndbg"
    url: https://github.com/pwndbg/pwndbg
---

## Why this matters

Static analysis tells you what code *could* do; a debugger shows what it *does* with real inputs. Stopping at the right instruction and reading registers and memory confirms hypotheses in seconds: the decrypted string, the computed checksum, the branch actually taken. On Linux the standard debugger is **GDB**; x64dbg and WinDbg play the same role on Windows.

## Essential commands

| Command | Meaning |
|---|---|
| `gdb -q ./prog`, `run ARGS` | Start the program under the debugger |
| `starti` | Stop at the very first instruction (useful for stripped and packed binaries) |
| `break main`, `break *0x401198` | Breakpoint at a symbol or address |
| `info registers`, `print/x $rax` | Show registers |
| `x/8xg $rsp`, `x/s $rdi`, `x/10i $rip` | Examine memory as hex quadwords, a string, instructions |
| `stepi` / `nexti` | One instruction, into / over calls |
| `continue`, `finish` | Run to the next breakpoint / until the current function returns |
| `watch *(int*)0x404028` | Stop when memory changes (hardware watchpoint) |
| `set $eax = 1` | Change a register (test a hypothesis) |
| `info proc mappings` | Memory map, including the PIE base address |
| `set disassembly-flavor intel` | Intel syntax |

Extensions such as **GEF** and **pwndbg** display registers, stack and disassembly automatically at each stop.

## Confirming the crackme algorithm

From lesson 2.1 we believe the key's hash modulo 977 is compared with 123 at a `cmp edx,0x7b`. Let's break there and look, using a non-PIE build (fixed addresses) of the same program, stripped:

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

GDB can run commands from a file (`-batch -x`), which makes analysis repeatable. We find the address of the comparison with objdump and generate the script:

```text
set pagination off
break *0x401198
run TESTKEYS
print/d $edx
x/s $rbx
run AAAAAAYR
print/d $edx
x/s $rbx
kill
----
Breakpoint 1 at 0x401198

Breakpoint 1, 0x0000000000401198 in ?? ()
$1 = 683
0x7fffffff582d:	"TESTKEYS"

Breakpoint 1, 0x0000000000401198 in ?? ()
$2 = 123
0x7fffffff582d:	"AAAAAAYR"
[Inferior 1 (process 25037) killed]
```

With `TESTKEYS` the remainder in `edx` is 683, not 123, so the program will reject it; with `AAAAAAYR` it is exactly 123 and `rbx` still points at our key: hypothesis confirmed. (GDB asks before restarting a running program; in batch mode it answers yes automatically.)

## Stepping through unknown code

A typical session on an unfamiliar function:

1. Break at its entry; note arguments (`rdi`, `rsi`, ... from lesson 2.2) with `x/s` or `x/4xg`.
2. `finish` to see the return value in `rax` without stepping through everything.
3. If it's interesting, step through with `nexti`, watching how buffers change.
4. Use watchpoints to find **who writes** a value (for example where a decryption routine fills a buffer).

## PIE and ASLR

For PIE binaries, addresses in the file are offsets from a random base. Options: `starti` then `info proc mappings` to read the base and add the offset; GEF's `pie breakpoint`; or disable randomisation for debugging (GDB does this by default with `set disable-randomization on`, so the base is usually 0x555555554000).

## Anti-debugging, briefly

Some programs detect debuggers (`ptrace(PTRACE_TRACEME)` failing, timing checks, reading `/proc/self/status` for `TracerPid`). Lesson 5.3 covers recognising and handling these.

## Common mistakes

- **Breaking on the wrong address** after PIE relocation.
- **Using `stepi` through library calls** instead of `nexti` and `finish`.
- **Debugging malware outside an isolated VM.**
- **Not scripting** repetitive debugging, so results can't be reproduced.

## Try it

A program decrypts a configuration block at startup and you want to see the plaintext. You know it calls a function at offset 0x1a40 with a buffer pointer as the first argument and a length as the second. How would you get the plaintext with GDB?

Possible answer: in an isolated VM, `starti`, find the PIE base with `info proc mappings`, set `break *(base + 0x1a40)`, `continue`; at the breakpoint save the arguments (`set $buf = $rdi`, `set $len = $rsi`), run `finish` so the function completes, then `x/s $buf` or `dump binary memory config.bin $buf $buf+$len` to save the decrypted bytes.

## Summary

- Debuggers confirm static hypotheses by stopping execution and inspecting registers and memory.
- Know breakpoints, examining memory, stepping, finish, watchpoints and register changes; script GDB for repeatability.
- Handle PIE relocation and watch for anti-debugging.

## Key terms

- **Breakpoint:** A point where execution stops for inspection.
- **Watchpoint:** A stop triggered when memory changes.
- **Single-stepping:** Executing one instruction at a time.
- **GDB script:** A file of GDB commands run automatically.
- **PIE base:** The random load address of a position-independent binary.
