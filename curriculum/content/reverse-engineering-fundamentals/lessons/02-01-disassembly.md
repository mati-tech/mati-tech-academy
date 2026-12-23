---
title: Disassembly
module: 2
position: 1
minutes: 35
objectives:
  - Disassemble with objdump
  - Read x86-64 instructions in AT&T and Intel syntax
  - Find main and important functions
skills: [binary-static-analysis]
sources:
  - title: "GNU binutils: objdump"
    url: https://sourceware.org/binutils/docs/binutils/objdump.html
  - title: "Intel 64 and IA-32 Architectures Software Developer's Manuals"
    url: https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html
  - title: "Félix Cloutier: x86 and amd64 instruction reference"
    url: https://www.felixcloutier.com/x86/
---

## Why this matters

A **disassembler** turns machine-code bytes back into assembly instructions. It's the foundation of static analysis: decompilers build on it, and when a decompiler gets confused (obfuscation, unusual compilers), the disassembly is the ground truth. You need to read it comfortably, at least for the common instructions compilers emit.

## Two syntaxes

The same instruction looks different in the two common syntaxes:

| Intel (Ghidra, IDA, Windows docs) | AT&T (GNU default) |
|---|---|
| `mov rax, QWORD PTR [rbp-0x18]` | `mov -0x18(%rbp),%rax` |
| destination first | source first |
| `add esi, 0x5` | `add $0x5,%esi` |

`objdump -M intel` switches GNU tools to Intel syntax; this course uses Intel.

## The instructions you'll see most

| Group | Instructions | Meaning |
|---|---|---|
| Data movement | `mov`, `movzx` (zero-extend), `movsx` (sign-extend), `lea` (compute an address, often used for arithmetic) | Copy and compute |
| Arithmetic | `add`, `sub`, `imul`, `div`/`idiv`, `shl`/`shr`/`sar`, `neg`, `inc` | Maths |
| Logic | `and`, `or`, `xor` (`xor eax,eax` sets eax to 0), `not`, `test` | Bits and checks |
| Compare | `cmp a, b` (sets flags from a − b), `test a, b` (a AND b) | Prepare branches |
| Branches | `jmp`, `je`/`jz`, `jne`, `jl`/`jg` (signed), `jb`/`ja` (unsigned), `call`, `ret` | Control flow |
| Stack | `push`, `pop`, `leave` | Frames and saving registers |

Registers: `rax`…`r15` are 64-bit; `eax` is the low 32 bits of `rax` (writing it clears the upper half), `ax` 16 bits, `al` 8 bits; `rip` is the instruction pointer.

## Finding main in a stripped binary

The crackme from lesson 1.3 has no symbols. The **entry point** (`_start`) calls `__libc_start_main` with the address of `main` in `rdi` (first argument):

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

```text
  Entry point address:               0x10a0
    10a0:	endbr64
    10a4:	xor    ebp,ebp
    10a6:	mov    r9,rdx
    10a9:	pop    rsi
    10aa:	mov    rdx,rsp
    10ad:	and    rsp,0xfffffffffffffff0
    10b1:	push   rax
    10b2:	push   rsp
    10b3:	xor    r8d,r8d
    10b6:	xor    ecx,ecx
    10b8:	lea    rdi,[rip+0xca]
    10bf:	call   QWORD PTR [rip+0x2f13]
```

The `lea rdi,[rip+0xca]` before the indirect call to `__libc_start_main` (through the GOT) points to main. Addresses relative to `rip` are counted from the **next** instruction: 0x10bf + 0xca = 0x1189. Let's disassemble from there to its `ret` (objdump's comments, which guess names like `<__fprintf_chk@plt+0x...>` in a stripped file, are removed for readability):

```text
main is at 0x1189
    1189:	endbr64
    118d:	push   rbx
    118e:	cmp    edi,0x2
    1191:	jne    11f7 
    1193:	mov    rbx,QWORD PTR [rsi+0x8]
    1197:	mov    rdi,rbx
    119a:	call   1080 <strlen@plt>
    119f:	cmp    rax,0x8
    11a3:	jne    121e 
    11a5:	mov    rcx,rbx
    11a8:	lea    rdi,[rbx+0x8]
    11ac:	mov    eax,0x0
    11b1:	movzx  edx,BYTE PTR [rcx]
    11b4:	lea    esi,[rdx-0x41]
    11b7:	cmp    sil,0x19
    11bb:	ja     121e 
    11bd:	mov    esi,eax
    11bf:	shl    esi,0x5
    11c2:	sub    esi,eax
    11c4:	movsx  edx,dl
    11c7:	lea    eax,[rdx+rsi*1]
    11ca:	add    rcx,0x1
    11ce:	cmp    rcx,rdi
    11d1:	jne    11b1 
    11d3:	mov    ecx,0x3d1
    11d8:	mov    edx,0x0
    11dd:	div    ecx
    11df:	cmp    edx,0x7b
    11e2:	jne    121e 
    11e4:	lea    rdi,[rip+0xe45]
    11eb:	call   1070 <puts@plt>
    11f0:	mov    eax,0x0
    11f5:	jmp    122f 
    11f7:	mov    rcx,QWORD PTR [rsi]
    11fa:	lea    rdx,[rip+0xe03]
    1201:	mov    esi,0x2
    1206:	mov    rdi,QWORD PTR [rip+0x2e13]
    120d:	mov    eax,0x0
    1212:	call   1090 <__fprintf_chk@plt>
    1217:	mov    eax,0x2
    121c:	jmp    122f 
    121e:	lea    rdi,[rip+0xdf6]
    1225:	call   1070 <puts@plt>
    122a:	mov    eax,0x1
    122f:	pop    rbx
    1230:	ret
```

## Reading it

The compiler **inlined** `check` into `main` (at `-O1`), so there's one function. Annotated:

- `cmp edi,0x2` / `jne` → `if (argc != 2)` goes to the usage message (the `stderr` path with `mov esi,0x2`: the fortify flag argument, then `mov eax,0x2` as the return value).
- `mov rbx,[rsi+0x8]` → `argv[1]` (each pointer is 8 bytes); `call strlen`; `cmp rax,0x8` / `jne fail`.
- The loop: `movzx edx, BYTE PTR [rcx]` loads a character; `lea esi,[rdx-0x41]` / `cmp sil,0x19` / `ja fail` checks `'A' <= c <= 'Z'` with one unsigned comparison (c − 65 ≤ 25).
- `shl esi,0x5` / `sub esi,eax` computes `sum * 32 − sum = sum * 31`; then adds the character.
- After the loop: `div ecx` with `ecx = 0x3d1` (977); `cmp edx,0x7b` (123): the remainder must be 123.
- Success: `puts` with one string, `eax = 0`; failure: `puts` with the other, `eax = 1`.

We've recovered the whole algorithm: an 8-letter uppercase key whose polynomial hash mod 977 equals 123.

## Linear sweep and recursive descent

objdump uses **linear sweep**: it decodes bytes in order, which can be confused by data embedded in code. Ghidra and IDA use **recursive descent**, following jumps and calls from known entry points, which handles embedded data better but can miss code reached only through computed jumps.

## Common mistakes

- **Mixing up AT&T and Intel operand order.**
- **Ignoring signed versus unsigned jumps** (`jl` versus `jb`).
- **Reading every function** instead of following from main, interesting strings and imports.
- **Trusting objdump's symbol guesses** in stripped binaries.

## Try it

Write a small "keygen" in Python that finds a valid key for this crackme, and explain why the check is weak.

Possible answer: search keys of eight letters, computing `s = s * 31 + ord(c)` modulo 2³² and testing `s % 977 == 123`; about one in 977 random keys passes, so random search succeeds within a few thousand attempts (for example by trying keys with `itertools.product` over the alphabet and stopping at the first hit: `AAAAAAYR`, which the compiled program accepts). It's weak because the algorithm runs entirely on the client, the space of valid keys is huge, and anyone with a disassembler can read it: real licensing uses signatures verified with a public key, or server-side checks.

## Summary

- Disassemblers translate machine code to assembly; learn Intel and AT&T syntax and the common instruction groups.
- In stripped Linux binaries, find main through the entry point's call to `__libc_start_main`.
- Read assembly by mapping comparisons, branches, loops and calls back to C constructs.

## Key terms

- **Disassembler:** A tool translating machine code into assembly.
- **Entry point:** The address where execution begins (`_start`).
- **Inlining:** The compiler copying a function's body into its caller.
- **Linear sweep / recursive descent:** Two disassembly strategies.
- **Flags:** CPU status bits set by comparisons and used by conditional jumps.
