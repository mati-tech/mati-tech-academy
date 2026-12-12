---
title: From C to machine code
module: 2
position: 3
minutes: 30
objectives:
  - Follow the preprocessing, compiling, assembling and linking stages
  - Generate and read compiler assembly output
  - Disassemble object files and executables with objdump
  - See how optimisation changes the generated code
skills: [assembly-programming]
sources:
  - title: "GCC manual: Overall options (-E, -S, -c)"
    url: https://gcc.gnu.org/onlinedocs/gcc/Overall-Options.html
  - title: "GNU Binutils: objdump"
    url: https://sourceware.org/binutils/docs/binutils/objdump.html
  - title: "Compiler Explorer"
    url: https://godbolt.org/
---

## Why this matters

The compiler is the bridge between the code you write and the instructions the CPU runs. Being able to look at its output answers questions like "is this loop vectorised?", "why is this slow?" and "what does this crash address mean?". It's also the best way to learn assembly: write C, see what the compiler makes of it.

## The four stages

```text
sum.c  --preprocessor-->  sum.i  --compiler-->  sum.s  --assembler-->  sum.o  --linker-->  sum (executable)
```

`gcc` runs them all, but you can stop after each:

- `gcc -E sum.c` prints the preprocessed source (headers included, macros expanded);
- `gcc -S sum.c` produces assembly in `sum.s`;
- `gcc -c sum.c` produces an **object file** `sum.o`: machine code with unresolved references;
- `gcc sum.o main.o -o prog` **links** object files and libraries into an executable, filling in addresses.

## Compiler output

```c
// file: sum.c
long sum(const long *a, long n) {
    long total = 0;
    for (long i = 0; i < n; i++) total += a[i];
    return total;
}
```

At `-O1`, in Intel syntax, without the extra directives (`-fno-asynchronous-unwind-tables` and `-fcf-protection=none` remove some of them, and `grep` hides the rest):

```bash
gcc -O1 -S -masm=intel -fno-asynchronous-unwind-tables -fcf-protection=none sum.c -o - | grep -v '^\s*\.'
```

```text
sum:
	test	rsi, rsi
	jle	.L4
	mov	rax, rdi
	lea	rcx, [rdi+rsi*8]
	mov	edx, 0
	add	rdx, QWORD PTR [rax]
	add	rax, 8
	cmp	rax, rcx
	jne	.L3
	mov	rax, rdx
	ret
	mov	edx, 0
	jmp	.L1
```

Reading it (labels like `.L3` were filtered out with the directives; on screen you'll see them):

- `a` arrives in `rdi`, `n` in `rsi`; the result is returned in `rax` (lesson 4.1).
- `test rsi, rsi` / `jle` skips the loop if n ≤ 0.
- `rax` becomes a pointer that walks the array, `rcx` holds the end address (a + n·8, computed by `lea`), and `rdx` holds the running total.
- The loop adds `QWORD PTR [rax]` (the current element) to `rdx`, advances the pointer by 8 bytes (one `long`) and repeats until it reaches the end; finally the total is copied into `rax`.

The compiler turned `a[i]` with an index into a moving pointer: a typical optimisation.

## Optimisation levels

- `-O0` (the default): straightforward code that keeps every variable in memory, easy to debug, slow.
- `-O1`, `-O2`: register allocation, removing redundant work, smarter loops.
- `-O3`: more aggressive, including **vectorisation** (processing several elements per instruction, lesson 5.3).
- `-Os`: optimise for size.

Compare the instruction counts of the same function:

```bash
for o in -O0 -O1 -O3; do printf "%s: " $o; gcc $o -S -masm=intel -fcf-protection=none -fno-asynchronous-unwind-tables sum.c -o - | grep -cE '^\s+[a-z]'; done
```

```text
-O0: 20
-O1: 13
-O3: 31
```

(The command counts instruction lines: directives start with a dot and labels start at the beginning of the line, so neither is counted.) The `-O3` version is longer because it handles several elements per instruction plus the leftovers, yet it's much faster on large arrays. Shorter isn't always faster.

## Disassembling machine code

`objdump` shows the actual bytes and their instructions:

```bash
gcc -O1 -fcf-protection=none -c sum.c -o sum.o && objdump -d -M intel --no-show-raw-insn sum.o | tail -n +7
```

```text
0000000000000000 <sum>:
   0:	test   rsi,rsi
   3:	jle    21 <sum+0x21>
   5:	mov    rax,rdi
   8:	lea    rcx,[rdi+rsi*8]
   c:	mov    edx,0x0
  11:	add    rdx,QWORD PTR [rax]
  14:	add    rax,0x8
  18:	cmp    rax,rcx
  1b:	jne    11 <sum+0x11>
  1d:	mov    rax,rdx
  20:	ret
  21:	mov    edx,0x0
  26:	jmp    1d <sum+0x1d>
```

Remove `--no-show-raw-insn` to see the machine-code bytes: x86 instructions are 1 to 15 bytes long. The numbers on the left are offsets within the function; the linker later places it at its final address.

Other useful tools: `nm` (list symbols), `readelf -a` (ELF file details), `gdb` (step through instructions, lesson 4.2), and **Compiler Explorer**, which shows the assembly for each line of C in your browser.

## Common mistakes

- **Reading `-O0` output** and concluding the compiler is dumb; look at `-O2`.
- **Expecting a line-by-line translation**: optimised code reorders, merges and removes work.
- **AT&T vs Intel confusion**: use `-masm=intel` and `objdump -M intel` consistently.
- **Benchmarking code compiled without optimisation.**

## Try it

1. Compile `int max(int a, int b) { return a > b ? a : b; }` with `gcc -O2 -S -masm=intel`. Is there a jump? What instruction replaces it?
2. Run `gcc -c` on a file that calls a function defined elsewhere, then `nm` on the object. How is the missing function shown?

Possible answers: 1. Usually no jump: gcc 13 emits `mov eax, edi`, `cmp esi, edi` and `cmovge eax, esi` (a conditional move) to pick the larger value without branching (lesson 5.2 explains why). 2. It's listed with `U` (undefined), to be resolved by the linker.

## Summary

- gcc preprocesses, compiles to assembly, assembles to object files and links them into an executable.
- `-S -masm=intel` shows assembly; `objdump -d -M intel` disassembles machine code.
- Optimisation levels change the code dramatically; vectorised code can be longer and faster.
- Compiler Explorer, `nm`, `readelf` and gdb help you see what's really there.

## Key terms

- **Object file:** Machine code with symbols not yet resolved.
- **Linker:** Combines object files and libraries into an executable.
- **Disassembler:** Turns machine code back into assembly text.
- **Optimisation level:** Compiler setting controlling how much it transforms code for speed or size.
- **ELF:** The executable file format used on Linux.
