---
title: Floating point and SIMD
module: 5
position: 3
minutes: 30
objectives:
  - Explain how IEEE 754 represents floating-point numbers
  - Predict rounding errors and special values (inf, NaN)
  - Use SSE registers and instructions for scalar and packed floats
  - Explain how SIMD and vectorisation speed up loops
skills: [data-representation, assembly-programming]
sources:
  - title: "David Goldberg: What Every Computer Scientist Should Know About Floating-Point Arithmetic"
    url: https://docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html
  - title: "Intel Intrinsics Guide"
    url: https://www.intel.com/content/www/us/en/docs/intrinsics-guide/index.html
---

## Why this matters

`0.1 + 0.2 == 0.3` is false in almost every programming language, and that surprises people who then find "bugs" in money calculations, physics engines and machine learning code. The cause is how hardware stores real numbers. The same hardware also has **SIMD** instructions that process 4, 8 or 16 numbers at once: the main reason image processing, video codecs and neural networks run fast on CPUs.

## IEEE 754

Floating-point numbers are stored like scientific notation in binary: **sign × 1.fraction × 2^exponent**.

| Type | Bits | Sign | Exponent | Fraction | Precision (decimal digits) |
| --- | --- | --- | --- | --- | --- |
| `float` (single) | 32 | 1 | 8 | 23 | About 7 |
| `double` | 64 | 1 | 11 | 52 | About 15–16 |

Consequences:

- Most decimal fractions (0.1, 0.2) **can't be represented exactly** in binary, just as 1/3 can't be written exactly in decimal. Every operation rounds to the nearest representable value.
- Gaps between representable numbers grow with the size of the number: adding 1 to 100,000,000.0f does nothing.
- **Special values:** `inf` (overflow or division by zero), `-inf`, and `NaN` ("not a number", such as 0/0 or sqrt(−1)). NaN is not equal to anything, even itself.

```c
// file: fp.c
#include <stdio.h>
#include <math.h>

int main(void) {
    double a = 0.1 + 0.2;
    printf("0.1 + 0.2 = %.17f\n", a);
    printf("equal to 0.3? %s\n", a == 0.3 ? "yes" : "no");
    printf("close to 0.3? %s\n", fabs(a - 0.3) < 1e-9 ? "yes" : "no");

    float big = 100000000.0f;
    printf("100000000.0f + 1 = %.1f\n", big + 1.0f);

    double zero = 0.0;
    double n = zero / zero;
    printf("1/0 = %f, 0/0 = %f, NaN == NaN? %s\n", 1.0 / zero, n, n == n ? "yes" : "no");
    return 0;
}
```

```text
0.1 + 0.2 = 0.30000000000000004
equal to 0.3? no
close to 0.3? yes
100000000.0f + 1 = 100000000.0
1/0 = inf, 0/0 = -nan, NaN == NaN? no
```

(glibc prints `-nan` because the NaN produced here has its sign bit set; the sign of a NaN carries no meaning.)

Rules of thumb: compare floats with a **tolerance**; use integers (cents) or decimal libraries for **money**; be careful when subtracting nearly equal numbers or adding numbers of very different sizes.

## Floating point on x86-64

x86-64 does floating point in the **SSE/AVX vector registers**: `xmm0`–`xmm15` (128 bits), `ymm` (256 bits, AVX) and `zmm` (512 bits, AVX-512, on some processors). In the System V convention, float and double arguments go in `xmm0`–`xmm7` and results come back in `xmm0`.

Scalar instructions work on one value in the low part of a register: `addsd xmm0, xmm1` (add **s**calar **d**ouble), `mulss` (scalar single). **Packed** instructions work on all lanes at once: `addps` adds **four** floats in one instruction.

## SIMD in assembly

Add two float arrays four elements at a time (n must be a multiple of 4 here, to keep the example short):

```nasm
; file: vadd.asm
default rel
section .text
global vadd4

; void vadd4(float *dst, const float *a, const float *b, long n)
; dst in rdi, a in rsi, b in rdx, n in rcx (multiple of 4)
vadd4:
    xor eax, eax                    ; i = 0
.loop:
    cmp rax, rcx
    jge .done
    movups xmm0, [rsi + rax*4]      ; load a[i..i+3]  (u = unaligned allowed)
    movups xmm1, [rdx + rax*4]      ; load b[i..i+3]
    addps  xmm0, xmm1               ; four additions in one instruction
    movups [rdi + rax*4], xmm0      ; store dst[i..i+3]
    add rax, 4
    jmp .loop
.done:
    ret

section .note.GNU-stack noalloc noexec nowrite progbits
```

```c
// file: vmain.c
#include <stdio.h>

void vadd4(float *dst, const float *a, const float *b, long n);

int main(void) {
    float a[8] = {1, 2, 3, 4, 5, 6, 7, 8};
    float b[8] = {0.5f, 0.5f, 0.5f, 0.5f, 10, 20, 30, 40};
    float c[8];
    vadd4(c, a, b, 8);
    for (int i = 0; i < 8; i++) printf("%g ", c[i]);
    printf("\n");
    return 0;
}
```

```text
1.5 2.5 3.5 4.5 15 26 37 48
```

## Vectorisation without assembly

You rarely write SIMD assembly by hand:

- **Compilers auto-vectorise** simple loops at `-O3` (or `-O2` in recent gcc versions for some loops); `-march=native` lets them use AVX on your machine. Check with `-fopt-info-vec`.
- **Intrinsics** are C functions that map to SIMD instructions, such as `_mm_add_ps` from `<immintrin.h>`.
- **Libraries** (BLAS, image and ML libraries) already contain tuned SIMD code.

Choosing wider instructions isn't free: binaries using AVX-512 won't run on processors without it, so software checks CPU features (`cpuid`) or targets a common baseline.

## Common mistakes

- **Comparing floats with `==`.**
- **Using floating point for money.**
- **Forgetting that float has only about 7 significant digits.**
- **Misaligned or out-of-bounds vector loads** (handle the leftover elements when n isn't a multiple of the vector width).

## Try it

1. Predict, then check in C: is `1e16 + 1.0 == 1e16` true for `double`?
2. Change `vadd4` to also handle n not divisible by 4 (process the leftovers one at a time with `movss` and `addss`).

Possible answers: 1. Yes: doubles have about 15–16 significant digits, so the gap between neighbouring doubles near 1e16 is 2, and 1e16 + 1 rounds back to 1e16. 2. After the vector loop (running while i + 4 ≤ n), add a scalar loop: `movss xmm0, [rsi + rax*4]`, `addss xmm0, [rdx + rax*4]`, `movss [rdi + rax*4], xmm0`, `inc rax`, until i == n.

## Summary

- IEEE 754 floats store sign, exponent and fraction; most decimals are rounded; inf and NaN are special.
- Compare with tolerances; use integers or decimals for money.
- x86-64 uses xmm/ymm/zmm registers; scalar (`addsd`) and packed (`addps`) instructions.
- SIMD processes several values per instruction; compilers, intrinsics and libraries usually provide it.

## Key terms

- **IEEE 754:** The standard for floating-point formats and arithmetic.
- **Rounding error:** The difference between a real value and its stored approximation.
- **NaN:** "Not a number", the result of invalid operations.
- **SIMD:** Single instruction, multiple data.
- **Packed instruction:** An instruction operating on all lanes of a vector register.
- **Vectorisation:** Converting a loop to use SIMD instructions.
