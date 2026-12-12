---
title: "Arrays, pointers and strings in assembly"
module: 4
position: 3
minutes: 30
objectives:
  - Walk arrays with indexes and with pointers
  - Use scaled addressing for different element sizes
  - Process C strings byte by byte
  - Test assembly functions from C
skills: [assembly-programming]
sources:
  - title: "Felix Cloutier: MOVZX and CMOVcc"
    url: https://www.felixcloutier.com/x86/movzx
  - title: "Bryant and O'Hallaron: CS:APP, 3.8 Array allocation and access"
    url: https://csapp.cs.cmu.edu/
---

## Why this matters

In C, `a[i]` and `*p` look simple. In memory, they're an address plus an offset times an element size, and that's exactly what you write in assembly. Working through arrays and strings at this level makes pointer arithmetic, buffer overruns and off-by-one errors impossible to misunderstand.

## Arrays are address + index × size

For `int a[]` (4-byte elements) at address `rdi`, element `i` is at `rdi + i*4`; for `long` (8 bytes), `rdi + i*8`. x86-64's scaled addressing (lesson 2.2) does this in one operand: `[rdi + rcx*4]`.

## Three functions, tested from C

```nasm
; file: arrays.asm
default rel
section .text
global array_max, my_strlen, count_char

; int array_max(const int *a, long n)      a in rdi, n in rsi (n >= 1)
array_max:
    mov eax, [rdi]              ; best = a[0]
    mov ecx, 1                  ; i = 1
.loop:
    cmp rcx, rsi
    jge .done
    mov edx, [rdi + rcx*4]      ; a[i]
    cmp edx, eax
    cmovg eax, edx              ; if (a[i] > best) best = a[i]   (signed, no branch)
    inc rcx
    jmp .loop
.done:
    ret

; long my_strlen(const char *s)            s in rdi
my_strlen:
    mov rax, rdi                ; p = s
.next:
    cmp byte [rax], 0           ; *p == '\0' ?
    je .end
    inc rax                     ; p++
    jmp .next
.end:
    sub rax, rdi                ; length = p - s
    ret

; long count_char(const char *s, char c)   s in rdi, c in sil
count_char:
    xor eax, eax                ; count = 0
.scan:
    movzx edx, byte [rdi]       ; load one byte, zero-extended
    test dl, dl
    jz .finish                  ; end of string
    cmp dl, sil
    jne .skip
    inc rax
.skip:
    inc rdi
    jmp .scan
.finish:
    ret

section .note.GNU-stack noalloc noexec nowrite progbits
```

```c
// file: test_arrays.c
#include <assert.h>
#include <stdio.h>
#include <string.h>

int array_max(const int *a, long n);
long my_strlen(const char *s);
long count_char(const char *s, char c);

int main(void) {
    int a[] = {3, -7, 42, 0, 17};
    int neg[] = {-5, -2, -9};
    assert(array_max(a, 5) == 42);
    assert(array_max(neg, 3) == -2);
    assert(array_max(a, 1) == 3);

    const char *words[] = {"", "a", "assembly", "hello, world"};
    for (int i = 0; i < 4; i++)
        assert(my_strlen(words[i]) == (long)strlen(words[i]));

    assert(count_char("mississippi", 's') == 4);
    assert(count_char("mississippi", 'z') == 0);
    assert(count_char("", 'a') == 0);

    printf("max = %d, strlen(\"assembly\") = %ld, 's' in mississippi = %ld\n",
           array_max(a, 5), my_strlen("assembly"), count_char("mississippi", 's'));
    printf("all tests passed\n");
    return 0;
}
```

```bash
nasm -f elf64 arrays.asm -o arrays.o && gcc -Wall test_arrays.c arrays.o -o test_arrays && ./test_arrays
```

```text
max = 42, strlen("assembly") = 8, 's' in mississippi = 4
all tests passed
```

Notes:

- **`cmovg`** (conditional move) chooses without a jump, as compilers do (lesson 5.2 explains why it can be faster).
- **`my_strlen` walks a pointer** and subtracts the start, instead of keeping an index.
- **`movzx edx, byte [rdi]`** loads a single byte into a full register, avoiding leftovers in the upper bits.
- The second argument `char c` arrives in the low byte of `rsi`, called **`sil`**.
- Testing from C with `assert` and comparing with the C library (`strlen`) catches mistakes quickly, including edge cases such as the empty string.

## Pointers to pointers and structs

- An array of strings (`char *words[]`) is an array of 8-byte **addresses**: load `mov rsi, [rdi + rcx*8]` to get the i-th string pointer, then read bytes through it.
- A struct field is a fixed offset: for `struct { int id; long balance; }`, `balance` is at offset 8 (after 4 bytes of `id` and 4 bytes of padding for alignment), so `mov rax, [rdi + 8]`. `offsetof()` in C tells you the real offsets.

## Common mistakes

- **Wrong element size** in the scale (4 vs 8).
- **Reading past the end** of an array or string: assembly has no bounds checks.
- **Comparing full registers** when only a byte is valid (use `movzx` or byte registers).
- **Off-by-one loop limits** (`jle` instead of `jl`).

## Try it

1. Write `long array_sum(const long *a, long n)` in assembly and test it from C, including n = 0.
2. Write `void to_upper(char *s)` that changes lowercase ASCII letters to uppercase in place (hint: 'a'–'z' are 97–122; subtract 32).

Possible answers: 1. `xor eax, eax` / `xor ecx, ecx` / loop: `cmp rcx, rsi` / `jge .done` / `add rax, [rdi + rcx*8]` / `inc rcx` / `jmp .loop` / `.done: ret`. With n = 0 the loop body never runs and the result is 0. 2. Loop: `movzx eax, byte [rdi]`, `test al, al`, `jz .done`; `cmp al, 'a'`, `jb .next`; `cmp al, 'z'`, `ja .next`; `sub al, 32`, `mov [rdi], al`; `.next: inc rdi`, `jmp .loop`. (Unsigned comparisons work because the characters are bytes 0–255.)

## Summary

- Element i is at base + i × size; use scaled addressing `[base + index*scale]`.
- Walk strings byte by byte until the 0 terminator; `movzx` loads bytes cleanly.
- `cmov` selects values without branching.
- Test assembly functions from C with asserts and edge cases.

## Key terms

- **Scaled index:** An index register multiplied by 1, 2, 4 or 8 in an address.
- **Null terminator:** The 0 byte ending a C string.
- **Conditional move (cmov):** Copy a value only if a condition holds, without jumping.
- **Padding:** Unused bytes inserted to align struct fields.
