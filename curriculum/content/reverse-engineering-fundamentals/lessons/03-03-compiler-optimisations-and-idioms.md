---
title: Compiler optimisations and idioms
module: 3
position: 3
minutes: 30
objectives:
  - Recognise optimised code patterns
  - Identify inlined library functions
  - Spot common crypto and hashing constants
skills: [binary-static-analysis]
sources:
  - title: "Compiler Explorer"
    url: https://godbolt.org/
  - title: "Henry S. Warren: Hacker's Delight (division by constants)"
    url: https://en.wikipedia.org/wiki/Hacker%27s_Delight
  - title: "FindCrypt plug-in for Ghidra"
    url: https://github.com/d3v1l401/FindCrypt-Ghidra
---

## Why this matters

Release builds are optimised, and optimisers rewrite code in ways that look nothing like the source: divisions become multiplications, branches become bit tricks, small functions vanish into their callers. Recognising these **idioms** saves you from misreading them, and recognising **magic constants** can identify whole algorithms (CRC32, SHA-256, AES) instantly.

## Common optimisations

```c
// file: opt.c
#include <stdio.h>
unsigned per_day(unsigned seconds) { return seconds / 86400; }
int is_even(int x) { return x % 2 == 0; }
unsigned crc_step(unsigned c) { return (c >> 1) ^ (0xEDB88320u & -(c & 1)); }
int main(void) { printf("%u %d %08x\n", per_day(1000000), is_even(7), crc_step(1)); return 0; }
```

```text
11 0 edb88320
0000000000001170 <per_day>:
    1170:	mov    eax,edi
    1172:	mov    edx,0xc22e4507
    1177:	imul   rax,rdx
    117b:	shr    rax,0x30
    117f:	ret

0000000000001180 <is_even>:
    1180:	mov    eax,edi
    1182:	not    eax
    1184:	and    eax,0x1
    1187:	ret

0000000000001190 <crc_step>:
    1190:	mov    eax,edi
    1192:	shr    edi,1
    1194:	and    eax,0x1
    1197:	neg    eax
    1199:	and    eax,0xedb88320
    119e:	xor    eax,edi
    11a0:	ret
```

- **Division by a constant** becomes multiplication by a "magic number" and a shift: `x / 86400` = `(x × 0xc22e4507) >> 48`, because 0xc22e4507 ≈ 2⁴⁸ / 86400. To recover the divisor, compute 2^shift / magic (here 2⁴⁸ / 3257812231 ≈ 86400.0). Signed division adds correction steps for negative numbers.
- **Modulo by a power of two** becomes a bit mask; `x % 2 == 0` became `(~x) & 1`.
- **Branchless code**: `-(c & 1)` makes a mask of all ones or all zeros, replacing an `if`. The same idea produces `cmov`, `setcc` and `sbb` tricks.

Other patterns you'll meet:

| Pattern | Meaning |
|---|---|
| `lea eax,[rdi+rdi*4]` | `x * 5` (and `lea` with shifts for 3, 9, ...) |
| `imul`/`shl` instead of multiply by constants | Strength reduction |
| Loop unrolled 4× or 8×, `movdqu`/`pxor`/`pcmpeqb` | Vectorised loops (SSE/AVX) |
| `rep movsb`, `rep stosb`, or long runs of `mov` | Inlined `memcpy`/`memset` |
| `call` replaced by `jmp` at the end | Tail call |
| Function missing entirely | Inlined into its callers |
| Constant results with no computation | Constant folding |

## Recognising library code

Statically linked binaries (common for Go programs, embedded firmware and malware) include library functions without names. Approaches:

- **Signatures**: IDA FLIRT, Ghidra Function ID, and BinDiff/Diaphora against a compiled copy of the library with symbols.
- **Strings inside library code** (error messages from OpenSSL, zlib's "invalid distance too far back").
- **Behaviour**: a function taking a pointer and returning its length while scanning for zero is `strlen`.

Don't reverse-engineer `printf`; identify it and move on.

## Magic constants

| Constant | Algorithm |
|---|---|
| `0xEDB88320` (or `0x04C11DB7`) | CRC-32 (seen above) |
| `0x67452301`, `0xEFCDAB89`, `0x98BADCFE`, `0x10325476` | MD5 / SHA-1 initial state |
| `0x6A09E667`, `0xBB67AE85`, ... and round constants `0x428A2F98`... | SHA-256 |
| S-box beginning `63 7C 77 7B F2 6B 6F C5` | AES |
| `"expand 32-byte k"` | Salsa20 / ChaCha20 |
| `0x9E3779B9` | TEA/XTEA, also used in hashing (golden ratio) |
| `0x811C9DC5` and `0x01000193` | FNV-1a hash |
| `0x5BD1E995` | MurmurHash2 |

Plug-ins such as FindCrypt (Ghidra, IDA) and tools like `capa` (Mandiant) search for these automatically. A constant suggests the algorithm; check how it's used to confirm (custom variants and deliberate tweaks exist, especially in malware).

## Common mistakes

- **Reading magic-number multiplication as real arithmetic.**
- **Reversing inlined library code** line by line.
- **Assuming a constant proves an algorithm** without checking the surrounding logic.
- **Comparing debug-build intuition** with optimised release code.

## Try it

You find `mov eax,edi; mov edx,0xcccccccd; imul rax,rdx; shr rax,0x23`. What does it compute?

Possible answer: unsigned division by 10: 0xcccccccd = 3435973837 ≈ 2³⁵ / 10 (2³⁵ = 34359738368), and the shift is 35 (0x23). It's typical of code converting numbers to decimal digits.

## Summary

- Optimisers replace division with magic multiplication, use masks and branchless tricks, inline and vectorise.
- Identify library functions with signatures, strings and behaviour rather than reversing them.
- Magic constants point to algorithms like CRC-32, SHA-256 and AES; confirm by context.

## Key terms

- **Strength reduction:** Replacing expensive operations with cheaper ones.
- **Magic number division:** Division implemented by multiplication and shift.
- **Branchless code:** Computation that avoids conditional jumps.
- **Static linking:** Including library code inside the executable.
- **Function signature (FLIRT/Function ID):** Patterns identifying known library functions.
- **Magic constant:** A characteristic value identifying an algorithm.
