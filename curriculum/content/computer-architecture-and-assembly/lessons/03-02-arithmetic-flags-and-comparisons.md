---
title: "Arithmetic, flags and comparisons"
module: 3
position: 2
minutes: 30
objectives:
  - Use add, sub, inc, dec, neg, imul, and the logic and shift instructions
  - Explain the zero, sign, carry and overflow flags
  - Compare values with cmp and test
  - Inspect registers and flags with gdb
skills: [assembly-programming, data-representation]
sources:
  - title: "Intel SDM Volume 1: EFLAGS register"
    url: https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html
  - title: "Felix Cloutier: x86 and amd64 instruction reference"
    url: https://www.felixcloutier.com/x86/
  - title: "GDB documentation"
    url: https://sourceware.org/gdb/current/onlinedocs/gdb/
---

## Why this matters

Every decision in a program, every `if` and every loop condition, comes down to arithmetic that sets **flags** and a jump that reads them. Knowing which instruction sets which flag lets you write correct comparisons for signed and unsigned numbers, and read the conditions in compiler output.

## Arithmetic and logic instructions

| Instruction | Effect |
| --- | --- |
| `add a, b` / `sub a, b` | a = a + b / a = a − b |
| `inc a` / `dec a` | a = a + 1 / a − 1 (don't change CF) |
| `neg a` | a = −a |
| `imul a, b` | a = a × b (signed; the low bits are the same for unsigned) |
| `imul a, b, imm` | a = b × constant |
| `and`, `or`, `xor`, `not` | Bitwise operations |
| `shl a, n` / `shr a, n` | Shift left / logical shift right (unsigned) by n |
| `sar a, n` | Arithmetic shift right (keeps the sign: signed division by 2ⁿ, rounding down) |

Division (`div`, `idiv`) is special: it divides the 128-bit value in `rdx:rax` by its operand, leaving the quotient in `rax` and the remainder in `rdx`. Before a signed division, `cqo` sign-extends `rax` into `rdx`; before an unsigned one, clear `rdx` with `xor edx, edx`. Division by zero crashes the program (a "floating point exception" signal on Linux).

## The flags

Arithmetic and logic instructions set bits in `rflags`:

| Flag | Set when |
| --- | --- |
| **ZF** (zero) | The result is 0 |
| **SF** (sign) | The result's top bit is 1 (negative if signed) |
| **CF** (carry) | An unsigned overflow (carry out of, or borrow into, the top bit) |
| **OF** (overflow) | A signed overflow |

Watch them in gdb with the 8-bit additions from lesson 1.3:

```nasm
; file: flags.asm
section .text
global _start
_start:
    mov al, 200
    add al, 100          ; 300 doesn't fit in 8 bits
done1:
    mov al, 100
    add al, 50           ; 150 is too big for a signed byte
done2:
    mov rax, 60
    xor edi, edi
    syscall
```

```bash
nasm -f elf64 -g -F dwarf flags.asm -o flags.o && ld flags.o -o flags
gdb -q -batch -ex 'break done1' -ex 'break done2' -ex run \
    -ex 'p/u $al' -ex 'p $eflags' -ex continue -ex 'p/d (char)$al' -ex 'p $eflags' ./flags
```

```text
$1 = 44
$2 = [ CF IF ]
$3 = -106
$4 = [ PF SF IF OF ]
```

(Output filtered to the printed values.) The first addition gives 44 with **CF** set (unsigned overflow). The second gives −106 as a signed byte with **SF** and **OF** set (signed overflow). `PF` (parity) and `IF` (interrupts enabled) are other flags you can ignore for now.

## cmp and test

To compare without keeping a result:

- **`cmp a, b`** computes a − b, sets the flags, and throws the result away.
- **`test a, b`** computes a AND b, sets ZF and SF, and throws it away. `test rax, rax` is the standard way to check whether a register is zero or negative.

After `cmp a, b`, the flags tell you how a relates to b. Which flags to look at depends on whether the values are **signed** or **unsigned**, and that's exactly what the conditional jumps in the next lesson do for you:

| Relation | Signed jump | Unsigned jump |
| --- | --- | --- |
| a == b | `je` (ZF = 1) | `je` |
| a != b | `jne` | `jne` |
| a < b | `jl` (SF ≠ OF) | `jb` ("below", CF = 1) |
| a <= b | `jle` | `jbe` |
| a > b | `jg` | `ja` ("above") |
| a >= b | `jge` | `jae` |

The same bits can compare differently: after `cmp al, bl` with al = 0xFF and bl = 0x01, `jl` jumps (−1 < 1, signed) but `jb` doesn't (255 > 1, unsigned).

## Common mistakes

- **Using signed jumps for unsigned values** (or the reverse), for example for sizes and addresses.
- **Forgetting that `inc` and `dec` don't touch CF.**
- **Not preparing `rdx` before `div` or `idiv`**, giving wrong results or a crash.
- **Clobbering flags** between `cmp` and the jump with another arithmetic instruction (`mov` and `lea` don't change flags).

## Try it

1. Using `shl` and `add`, compute rax × 10 without `imul`. (Hint: 10x = 8x + 2x.)
2. After `mov eax, 7` / `cmp eax, 9`, which flags are set? Which of `jl`, `jg`, `jb`, `ja` would jump?
3. Divide 100 by 7 with `div` and give the registers holding the quotient and remainder.

Possible answers: 1. `lea rbx, [rax + rax]` (2x), `shl rax, 3` (8x), `add rax, rbx`. Or simply `lea rax, [rax + rax*4]` then `add rax, rax`. 2. 7 − 9 = −2: SF and CF are set (borrow), ZF and OF clear. `jl` and `jb` jump; `jg` and `ja` don't. 3. `mov eax, 100`, `xor edx, edx`, `mov ecx, 7`, `div rcx` gives `rax` = 14 (quotient), `rdx` = 2 (remainder).

## Summary

- `add`, `sub`, `imul`, logic and shift instructions do the work; `div`/`idiv` use `rdx:rax`.
- ZF, SF, CF and OF describe the result; CF is unsigned overflow, OF signed.
- `cmp` subtracts and `test` ANDs only to set flags.
- Choose signed (`jl`, `jg`…) or unsigned (`jb`, `ja`…) conditions to match your data.

## Key terms

- **Flag:** A bit in rflags describing the last result.
- **cmp / test:** Instructions that set flags from a subtraction / AND without storing it.
- **Arithmetic shift:** A right shift that preserves the sign bit.
- **Logical shift:** A shift that fills with zeros.
- **gdb:** The GNU debugger.
