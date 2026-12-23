---
title: Recovering data structures
module: 3
position: 2
minutes: 30
objectives:
  - Recognise arrays, structs and strings in memory
  - Infer struct layouts from accesses
  - Identify linked structures
skills: [binary-static-analysis]
sources:
  - title: "Wikipedia: Ghidra"
    url: https://en.wikipedia.org/wiki/Ghidra
  - title: "Wikipedia: Data structure alignment"
    url: https://en.wikipedia.org/wiki/Data_structure_alignment
---

## Why this matters

Programs are mostly about data. Once you know that `[rdi+0x10]` is a price and `[rdi+0x18]` is the next element in a list, the code reads itself. Machine code has no types or field names, only **offsets and sizes**, so recovering structures is a central RE skill.

## What memory accesses reveal

| Pattern | Likely meaning |
|---|---|
| `[base + index*4]` in a loop | Array of 4-byte values (int, float) |
| `[base + index*8]` | Array of pointers or 8-byte values |
| `[reg + 0x8]`, `[reg + 0x10]` with a constant base register | Fields of a struct |
| `movzx eax, BYTE PTR [...]` | `char` or `uint8_t` |
| `movsd xmm0, [...]` / `addsd` | `double` |
| `mov reg, [reg + K]` repeated in a loop until zero | Linked list (`p = p->next`) |
| Calls to `malloc(0x20)` then writes at offsets 0, 8, 0x10, 0x18 | Allocation of a 32-byte struct |
| Pointer at offset 0 of an object used for an indirect call | C++ vtable |

## An example

```c
// file: st.c
#include <stdio.h>
#include <stdlib.h>

struct item {
    int id;
    char name[12];
    double price;
    struct item *next;
};

double total_over(struct item *head, double min) {
    double sum = 0;
    for (struct item *p = head; p; p = p->next)
        if (p->price > min) sum += p->price;
    return sum;
}

int main(void) {
    struct item c = {3, "cable", 250.0, NULL}, b = {2, "mouse", 990.0, &c}, a = {1, "keyboard", 2490.0, &b};
    printf("sizeof(struct item) = %zu, total = %.1f\n", sizeof(struct item), total_over(&a, 500.0));
    return 0;
}
```

```text
sizeof(struct item) = 32, total = 3480.0
0000000000001149 <total_over>:
    1149:	test   rdi,rdi
    114c:	je     116e
    114e:	pxor   xmm2,xmm2
    1152:	jmp    115d
    1154:	mov    rdi,QWORD PTR [rdi+0x18]
    1158:	test   rdi,rdi
    115b:	je     1172
    115d:	movsd  xmm1,QWORD PTR [rdi+0x10]
    1162:	comisd xmm1,xmm0
    1166:	jbe    1154
    1168:	addsd  xmm2,xmm1
    116c:	jmp    1154
    116e:	pxor   xmm2,xmm2
    1172:	movapd xmm0,xmm2
    1176:	ret
```

Pretend we don't have the source. From `total_over`:

- `rdi` is a pointer (`test rdi,rdi` checks for NULL); `xmm0` is a double argument (`min`); the result returns in `xmm0`.
- `movsd xmm1,[rdi+0x10]` → a **double at offset 0x10**; it's compared with `min` (`comisd`, `jbe` skips when ≤) and added to the sum.
- `mov rdi,[rdi+0x18]` then `test rdi,rdi` in a loop → a **pointer at offset 0x18 to the same kind of struct**: a linked list's `next`.
- Offsets 0x00–0x0f aren't used here; other functions (the ones creating items or printing them) would reveal them.

Recovered so far (in Ghidra's Structure Editor):

```text
struct item {           // size at least 0x20
    undefined fields_0x00[0x10];   // unknown yet
    double    price;               // 0x10
    struct item *next;             // 0x18
};
```

Applying this type to `rdi` turns the decompiler output into `for (p = head; p != NULL; p = p->next) if (min < p->price) sum += p->price;`.

## Alignment and padding

Compilers align fields to their size: a `double` sits at a multiple of 8, so a 4-byte `int` followed by a `double` leaves 4 bytes of **padding**. Here `int id` (4 bytes) plus `char name[12]` (12 bytes) fill offsets 0x00–0x0f exactly, so `price` lands at 0x10 and the struct is 32 bytes. Padding gaps in recovered structs are normal; don't invent fields for them.

## Strings and arrays

- C strings are NUL-terminated byte arrays: loops that stop at `test cl,cl` / `je` walk strings.
- Length-prefixed strings (Pascal style, many protocols) store the length first.
- `std::string` (C++), Go strings (pointer + length) and Rust `String` (pointer, capacity, length) have recognisable layouts.
- Arrays of structs show a constant stride: `[base + i*0x20 + 0x10]` is `items[i].price`.

## Common mistakes

- **Assuming every gap is a field**: it may be padding.
- **Guessing sizes from one function** without checking allocations and other users.
- **Confusing pointer-to-struct with array-of-struct.**
- **Ignoring signedness** (`movsx` versus `movzx`).

## Try it

A function calls `malloc(0x18)`, writes a pointer at offset 0, an 8-byte integer at offset 8 and another at offset 0x10, and other code reads `[rax]` with an index less than `[rax+8]` and doubles `[rax+0x10]` when they're equal. What is it?

Possible answer: a growable array (vector) header: `data` pointer at 0, `length` (size) at 8, `capacity` at 0x10; the code checks `index < length` before reading `data[index]`, and doubles the capacity (with `realloc`) when `length == capacity` on append.

## Summary

- Memory access patterns (offsets, sizes, strides, instruction types) reveal arrays, structs, strings and lists.
- Build structures incrementally in your tool and apply them to pointers to improve decompilation.
- Account for alignment, padding and language-specific layouts.

## Key terms

- **Offset:** A field's distance from the start of a structure.
- **Stride:** The distance between consecutive array elements.
- **Padding:** Unused bytes inserted for alignment.
- **Linked list:** Elements connected by pointers to the next element.
- **Vtable:** A table of function pointers used for C++ virtual calls.
