---
title: Control flow in assembly
module: 2
position: 3
minutes: 35
objectives:
  - Recognise if/else, loops and switch tables
  - Draw control-flow graphs
  - Reconstruct C from assembly
skills: [binary-static-analysis]
sources:
  - title: "Wikipedia: Control-flow graph"
    url: https://en.wikipedia.org/wiki/Control-flow_graph
  - title: "Wikipedia: Branch table"
    url: https://en.wikipedia.org/wiki/Branch_table
  - title: "Compiler Explorer"
    url: https://godbolt.org/
---

## Why this matters

High-level control structures disappear in compilation: `if`, `for`, `while` and `switch` all become comparisons and jumps. Recognising the shapes compilers produce lets you rebuild the structure quickly, instead of tracing every jump by hand.

## Basic blocks and control-flow graphs

A **basic block** is a straight run of instructions with one entry and one exit (ending in a jump, call or return). A **control-flow graph** (CFG) connects blocks with edges for each possible jump. Ghidra and IDA draw CFGs; patterns are easy to spot:

```text
if/else                      while / for                  do-while
  [cmp; jcc else]              [jmp cond]                   [body]
   /        \                  [body] <---+                 [cmp; jcc body] --+
[then]     [else]              [cond: cmp; jcc body] -+     ...  <------------+
   \        /
   [after]
```

Compilers often **invert conditions**: `if (x == 5) { A }` becomes `cmp x,5; jne skip; A; skip:`. Loops are often compiled as "test at the bottom" with an initial check or jump to the condition.

## A worked example

```c
// file: cf.c
#include <stdio.h>
#include <stdlib.h>

const char *command_name(int code) {
    switch (code) {
        case 0: return "status";
        case 1: return "start";
        case 2: return "stop";
        case 3: return "restart";
        case 4: return "reload";
        case 5: return "update";
        default: return "unknown";
    }
}

int count_vowels(const char *s) {
    int n = 0;
    while (*s) {
        char c = *s++;
        if (c == 'a' || c == 'e' || c == 'i' || c == 'o' || c == 'u') n++;
    }
    return n;
}

int main(int argc, char **argv) {
    int code = argc > 1 ? atoi(argv[1]) : 0;
    printf("%s %d\n", command_name(code), count_vowels(command_name(code)));
    return 0;
}
```

Compiled with optimisation as a non-PIE binary so that addresses are absolute and easy to follow:

```text
restart 2
0000000000401136 <command_name>:
  401136:	cmp    edi,0x5
  401139:	ja     401162 <command_name+0x2c>
  40113b:	mov    edi,edi
  40113d:	jmp    QWORD PTR [rdi*8+0x402038]
  401144:	mov    eax,0x402004
  401149:	ret
  40114a:	mov    eax,0x40200b
  40114f:	ret
  401150:	mov    eax,0x402010
  401155:	ret
  401156:	mov    eax,0x402018
  40115b:	ret
  40115c:	mov    eax,0x40201f
  401161:	ret
  401162:	mov    eax,0x402026
  401167:	ret
  401168:	mov    eax,0x402012
  40116d:	ret
```

## Switch statements and jump tables

A dense `switch` becomes a **jump table**:

1. `cmp edi,0x5` / `ja default`: one **unsigned** comparison handles both "> 5" and negative codes (negative numbers become huge unsigned values).
2. `jmp QWORD PTR [rdi*8+0x402038]`: jump through an array of 8-byte addresses indexed by `code`.

The table lives in `.rodata`; dumping it shows the six case addresses (little-endian), and the strings they load:

```text
 402000 01000200 73746174 75730073 746f7000  ....status.stop.
 402010 72657374 61727400 72656c6f 61640075  restart.reload.u
 402020 70646174 6500756e 6b6e6f77 6e002573  pdate.unknown.%s
 402030 2025640a 00000000 44114000 00000000   %d.....D.@.....
 402040 68114000 00000000 4a114000 00000000  h.@.....J.@.....
 402050 50114000 00000000 56114000 00000000  P.@.....V.@.....
 402060 5c114000 00000000                    \.@.....
```

Reading the table at 0x402038: `0x401144`, `0x401168`, `0x40114a`, ... So case 0 loads 0x402004 ("status") and case 1 jumps to 0x401168, which loads **0x402012**: that's in the middle of "restart". The compiler **merged** "start" into the tail of "restart" to save space: string addresses don't always point at the start of a visible string.

Sparse switches (`case 3`, `case 1000`, `case 70000`) become chains of comparisons or a binary search instead.

## Loops and a surprising condition

```text
000000000040116e <count_vowels>:
  40116e:	movzx  ecx,BYTE PTR [rdi]
  401171:	test   cl,cl
  401173:	je     4011a1 <count_vowels+0x33>
  401175:	mov    edx,0x0
  40117a:	mov    esi,0x104111
  40117f:	jmp    401188 <count_vowels+0x1a>
  401181:	movzx  ecx,BYTE PTR [rdi]
  401184:	test   cl,cl
  401186:	je     4011a6 <count_vowels+0x38>
  401188:	add    rdi,0x1
  40118c:	sub    ecx,0x61
  40118f:	cmp    cl,0x14
  401192:	ja     401181 <count_vowels+0x13>
  401194:	mov    rax,rsi
  401197:	shr    rax,cl
  40119a:	and    eax,0x1
  40119d:	add    edx,eax
  40119f:	jmp    401181 <count_vowels+0x13>
  4011a1:	mov    edx,0x0
  4011a6:	mov    eax,edx
  4011a8:	ret
```

- Entry: if the first byte is zero, return 0 (the `while` condition checked once before the loop).
- Loop: `add rdi,1` is `s++`; `sub ecx,0x61` / `cmp cl,0x14` / `ja` skips characters outside 'a'..'u' (0x61 + 20).
- The five comparisons became a **bit test**: `0x104111` has bits 0, 4, 8, 14 and 20 set, which are the offsets of a, e, i, o and u from 'a'. `shr rax,cl` / `and eax,1` extracts the bit, and `add edx,eax` adds it to the counter without a branch.

Recognising idioms like this (lesson 3.3) is what makes optimised code readable.

## Reconstructing C

A practical method:

1. Identify the function's arguments and return value (lesson 2.2).
2. Split into basic blocks and draw or view the CFG.
3. Find loops (back edges) and their exits; find if/else diamonds.
4. Name variables by role (`counter`, `index`, `ptr`).
5. Write pseudocode, then check it: compile your reconstruction and compare outputs (or assembly on Compiler Explorer).

## Common mistakes

- **Reading inverted conditions literally** (`jne` usually means the `if` was `==`).
- **Missing the unsigned trick** that bounds-checks negative values.
- **Assuming string addresses mark string starts.**
- **Ignoring back edges**, which reveal loops.

## Try it

You see `cmp eax,0x9` / `ja L_default` / `jmp [rax*8+table]`, and the table has ten entries, four of them identical to `L_default`. What was the source like?

Possible answer: a `switch` on an integer with cases from 0 to 9, where four of those values (the ones whose table entries point to `L_default`) have no explicit case and fall to `default`; values below 0 or above 9 also go to `default` thanks to the unsigned comparison.

## Summary

- Compilers turn control structures into comparisons and jumps; CFGs of basic blocks reveal the shapes.
- Dense switches become bounds checks plus jump tables in `.rodata`; sparse ones become comparison trees.
- Optimisers transform conditions (inverted jumps, bit tests, merged strings): reconstruct carefully and verify by recompiling.

## Key terms

- **Basic block:** A straight sequence of instructions with one entry and one exit.
- **Control-flow graph:** Blocks connected by possible jumps.
- **Jump table:** An array of code addresses indexed by a switch value.
- **Back edge:** A jump to an earlier block, indicating a loop.
- **String merging:** Sharing storage between strings with common tails.
