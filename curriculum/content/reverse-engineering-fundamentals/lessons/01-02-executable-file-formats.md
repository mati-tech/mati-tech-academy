---
title: Executable file formats
module: 1
position: 2
minutes: 30
objectives:
  - Describe ELF sections, segments and symbols
  - Compare ELF with PE and Mach-O
  - Explain loading and dynamic linking
skills: [binary-static-analysis]
sources:
  - title: "Linux man pages: elf(5)"
    url: https://man7.org/linux/man-pages/man5/elf.5.html
  - title: "Microsoft: PE format"
    url: https://learn.microsoft.com/en-us/windows/win32/debug/pe-format
  - title: "Wikipedia: Executable and Linkable Format"
    url: https://en.wikipedia.org/wiki/Executable_and_Linkable_Format
---

## Why this matters

An executable isn't just machine code: it's a structured container telling the operating system how to load it, which libraries it needs, where code and data live, and often which functions it contains. Reading that structure answers many questions before you look at a single instruction.

## ELF in brief

Linux, Android and most Unix-like systems use **ELF** (Executable and Linkable Format):

- **ELF header**: magic bytes `7f 45 4c 46` ("\x7fELF"), 32 or 64 bit, endianness, architecture, entry point.
- **Program headers (segments)**: what the loader maps into memory and with which permissions (read, write, execute).
- **Section headers**: the linker's view: `.text` (code), `.rodata` (constants and string literals), `.data` (initialised globals), `.bss` (zeroed globals), `.plt`/`.got` (dynamic linking), `.symtab`/`.dynsym` (symbols), `.debug_*` (debug info, if present).

Let's build a small program and look at it:

```c
// file: hello.c
#include <stdio.h>
#include <string.h>

static const char *GREETING = "Privet, %s!\n";
int counter = 7;           /* .data */
char buffer[64];           /* .bss  */

int main(int argc, char **argv) {
    const char *name = argc > 1 ? argv[1] : "world";
    strncpy(buffer, name, sizeof buffer - 1);
    printf(GREETING, buffer);
    return counter - 7;
}
```

```text
  Class:                             ELF64
  Type:                              DYN (Position-Independent Executable file)
  Machine:                           Advanced Micro Devices X86-64
  Entry point address:               0x1080
```

`DYN` means a position-independent executable (PIE), loaded at a random base address (ASLR). The main sections:

```text
.interp           PROGBITS        0000000000000318 000318 00001c 00   A  0   0  1
.dynsym           DYNSYM          00000000000003d8 0003d8 0000c0 18   A  7   1  8
.plt              PROGBITS        0000000000001020 001020 000030 10  AX  0   0 16
.text             PROGBITS        0000000000001080 001080 00015b 00  AX  0   0 16
.rodata           PROGBITS        0000000000002000 002000 000017 00   A  0   0  4
.got              PROGBITS        0000000000003fb0 002fb0 000050 08  WA  0   0  8
.data             PROGBITS        0000000000004000 003000 000020 00  WA  0   0  8
.bss              NOBITS          0000000000004020 003020 000060 00  WA  0   0 32
.symtab           SYMTAB          0000000000000000 003050 0003c0 18     29  19  8
```

Columns: name, type, virtual address, file offset, size, entry size, flags (`A` allocated in memory, `X` executable, `W` writable), link, info and alignment. `.bss` is `NOBITS`: it takes no space in the file and is zero-filled at load time. `.symtab` has no `A` flag: it isn't loaded, and `strip` removes it.

The segments, with permissions (`R`, `W`, `E`), show that code is read-and-execute and data is read-and-write but not executable (W^X). The last segment's memory size is larger than its file size because it includes `.bss`:

```text
  Type           Offset   VirtAddr           PhysAddr           FileSiz  MemSiz   Flg Align
  LOAD           0x000000 0x0000000000000000 0x0000000000000000 0x000678 0x000678 R   0x1000
  LOAD           0x001000 0x0000000000001000 0x0000000000001000 0x0001e9 0x0001e9 R E 0x1000
  LOAD           0x002000 0x0000000000002000 0x0000000000002000 0x0000fc 0x0000fc R   0x1000
  LOAD           0x002db0 0x0000000000003db0 0x0000000000003db0 0x000270 0x0002d0 RW  0x1000
```

## Dynamic linking

Most programs call functions in shared libraries (`libc.so.6`). The ELF lists **needed libraries**, and calls go through the **PLT** (procedure linkage table) and **GOT** (global offset table), which the dynamic linker (`ld-linux`) fills in at load time or on first call:

```text
 0x0000000000000001 (NEEDED)             Shared library: [libc.so.6]
__libc_start_main@GLIBC_2.34
strncpy@GLIBC_2.2.5
printf@GLIBC_2.2.5
__cxa_finalize@GLIBC_2.2.5
```

The imported function names (`strncpy`, `printf`) are a valuable hint about behaviour, even in stripped binaries.

## PE and Mach-O

| | ELF (Linux, Android) | PE (Windows) | Mach-O (macOS, iOS) |
|---|---|---|---|
| Magic | `\x7fELF` | `MZ` … `PE\0\0` | `0xfeedfacf` (64-bit) |
| Code section | `.text` | `.text` | `__TEXT,__text` |
| Imports | `.dynsym`, PLT/GOT | Import Address Table (IAT) | Lazy/non-lazy symbol pointers, stubs |
| Libraries | `.so` | `.dll` | `.dylib`, frameworks |
| Tools | readelf, objdump | PE-bear, CFF Explorer, dumpbin | otool, jtool2 |

Ghidra, IDA, Binary Ninja and radare2/rizin read all three.

## Common mistakes

- **Assuming section names are reliable**: malware can rename or strip them; segments are what the loader uses.
- **Forgetting PIE/ASLR** when comparing addresses between static tools and a running process.
- **Ignoring imports**, which often reveal the program's purpose quickly.
- **Mixing up file offsets and virtual addresses.**

## Try it

Using `readelf`, how would you tell whether a binary is 32- or 64-bit, which CPU it targets, whether it's position independent, and which libraries it needs?

Possible answer: `readelf -h` shows `Class` (ELF32/ELF64), `Machine` (for example x86-64, AArch64, ARM) and `Type` (`DYN` for PIE or shared objects, `EXEC` for fixed-address executables); `readelf -d` lists `NEEDED` libraries; `file` gives a quick summary of all of these.

## Summary

- ELF files contain a header, segments (what the loader maps, with permissions) and sections (the linker's view: code, constants, data, symbols).
- Dynamic linking resolves imported functions through the PLT and GOT; imports are strong behaviour hints.
- PE and Mach-O have equivalent structures; RE tools read all three.

## Key terms

- **ELF:** The executable format of Linux and many Unix-like systems.
- **Section / segment:** Linker view / loader view of parts of the file.
- **PIE:** Position-independent executable, loadable at any address.
- **ASLR:** Address space layout randomisation.
- **PLT / GOT:** Tables used to call dynamically linked functions.
- **Import:** A function used from a shared library.
