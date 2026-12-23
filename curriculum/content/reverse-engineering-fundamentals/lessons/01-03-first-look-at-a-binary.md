---
title: First look at a binary
module: 1
position: 3
minutes: 30
objectives:
  - Identify file type, architecture and protections
  - Extract strings, symbols and imports
  - Form hypotheses before deep analysis
skills: [binary-static-analysis]
sources:
  - title: "Linux man pages: strings(1)"
    url: https://man7.org/linux/man-pages/man1/strings.1.html
  - title: "Linux man pages: nm(1)"
    url: https://man7.org/linux/man-pages/man1/nm.1.html
  - title: "checksec.sh"
    url: https://github.com/slimm609/checksec
---

## Why this matters

Experienced analysts spend their first ten minutes on **triage**: a quick survey that shows what a binary probably does and where to look. A few commands reveal the platform, whether it's stripped or packed, which libraries and functions it uses, and human-readable strings such as messages, URLs and file paths.

## A practice target

We'll use a small licence-check program written for practice (a "crackme"), compiled and stripped like a release build:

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

## Identify the file

```text
crackme: ELF 64-bit LSB pie executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, for GNU/Linux 3.2.0, stripped
```

`stripped` means local symbol names (like `check`) were removed. Hashes identify the exact sample in reports and threat-intelligence lookups:

```text
64bbd3a7268d4954
size: 14472 bytes
```

(Your hash will differ: compilers and versions produce different bytes.)

## Strings

```text
/lib64/ld-linux-x86-64.so.2
strlen
stderr
libc.so.6
usage: %s LICENSE-KEY
Invalid licence key.
Licence accepted. Welcome to MatiCalc Pro!
```

The messages tell us there's a licence check with a success and a failure path, and the usage string tells us the key is a command-line argument. In real samples, look for URLs, IP addresses, registry keys, file paths, commands, user agents, error messages and base64 blobs. Use `strings -e l` for UTF-16 strings, common in Windows programs.

## Imports and symbols

```text
__fprintf_chk@GLIBC_2.3.4
__libc_start_main@GLIBC_2.34
puts@GLIBC_2.2.5
strlen@GLIBC_2.2.5
---
nm: crackme: no symbols
```

`strlen` suggests the key length is checked; `puts` and `__fprintf_chk` (the hardened `fprintf` that the compiler substitutes when `_FORTIFY_SOURCE` is enabled) print the messages. The local symbol table is gone ("no symbols"), so we'll have to find `check` ourselves in the next lessons.

## Protections

Security hardening affects how the binary behaves under attack and how you analyse it:

```text
PIE: yes
NX stack: yes
RELRO: yes (full)
Stack canary: no
```

The `checksec` tool reports the same properties in one command. No canary here because no function has a local array to protect.

## Entropy and packing

Compressed or encrypted (packed) code has **high entropy** (close to 8 bits per byte), few readable strings and few imports (often just `LoadLibrary`/`GetProcAddress` on Windows, or none on a static Linux binary). Tools such as `binwalk -E`, Detect It Easy (DIE) and PEiD-style signatures identify packers like UPX (lesson 5.3).

## Form hypotheses

After triage, write down what you think and what you need to confirm:

- "Takes a licence key as `argv[1]`; checks length (strlen) and some computed property; prints accept or reject."
- "Need to find the check function and reconstruct the algorithm."

## Common mistakes

- **Running the sample to "see what happens"** before static triage.
- **Trusting only one tool**; cross-check `file`, `readelf` and DIE.
- **Missing wide (UTF-16) strings.**
- **Not recording hashes** of what you analysed.

## Try it

You receive `invoice_viewer`, an ELF with almost no readable strings, only two imports, and a section with entropy 7.9. What do you conclude, and what's next?

Possible answer: it's probably packed or encrypted; the real code and imports are unpacked at runtime. Next: check for known packer signatures (UPX headers, DIE), try the packer's own unpacker if it's UPX, otherwise run it in an isolated VM under a debugger and dump memory after unpacking (lesson 5.3), recording the hash and keeping it contained.

## Summary

- Triage first: file type and architecture, hashes, strings, imports, symbols and protections.
- Stripped binaries lose local names but keep imports; strings and imports give quick behavioural hints.
- High entropy with few strings and imports suggests packing; write hypotheses to guide deeper analysis.

## Key terms

- **Triage:** A quick initial survey of a sample.
- **Stripped binary:** One with symbol names removed.
- **Hash:** A fingerprint identifying an exact file (SHA-256).
- **Entropy:** A measure of randomness; high values suggest compression or encryption.
- **Packer:** A tool that compresses or encrypts an executable and unpacks it at runtime.
- **RELRO, NX, PIE, canary:** Common binary hardening features.
