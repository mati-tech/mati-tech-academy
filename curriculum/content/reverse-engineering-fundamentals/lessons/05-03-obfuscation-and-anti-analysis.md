---
title: Obfuscation and anti-analysis
module: 5
position: 3
minutes: 35
objectives:
  - Recognise packing and obfuscation
  - Recognise anti-debugging tricks
  - Choose strategies to analyse protected code
skills: [malware-triage-analysis]
sources:
  - title: "UPX: the Ultimate Packer for eXecutables"
    url: https://upx.github.io/
  - title: "Unprotect Project: evasion techniques"
    url: https://unprotect.it/
  - title: "MITRE ATT&CK T1027: Obfuscated Files or Information"
    url: https://attack.mitre.org/techniques/T1027/
---

## Why this matters

Malware authors, and some commercial software vendors, make analysis deliberately hard: strings are encrypted, code is packed, control flow is scrambled, and the program changes behaviour when it notices a debugger or virtual machine. Recognising these techniques tells you what you're dealing with and which strategy will get you to the real logic fastest.

## Encoded strings

The simplest obfuscation hides strings so `strings` and YARA don't see them. This practice program XOR-encodes its "server" string and checks for a tracer:

```c
// file: obf.c
#include <stdio.h>
#include <string.h>

static const unsigned char enc[] = {   /* "https://c2.example.invalid/x" XOR 0x5a */
    0x32,0x2e,0x2e,0x2a,0x29,0x60,0x75,0x75,0x39,0x68,0x74,0x3f,0x22,0x3b,0x37,0x2a,
    0x36,0x3f,0x74,0x33,0x34,0x2c,0x3b,0x36,0x33,0x3e,0x75,0x22};

static int being_traced(void) {          /* reads TracerPid from /proc/self/status */
    FILE *f = fopen("/proc/self/status", "r");
    char line[128]; int pid = 0;
    while (f && fgets(line, sizeof line, f))
        if (sscanf(line, "TracerPid: %d", &pid) == 1) break;
    if (f) fclose(f);
    return pid != 0;
}

int main(void) {
    if (being_traced()) { puts("nothing to see here"); return 0; }
    char url[sizeof enc + 1];
    for (size_t i = 0; i < sizeof enc; i++) url[i] = enc[i] ^ 0x5a;
    url[sizeof enc] = 0;
    printf("would contact %s\n", url);
    return 0;
}
```

```text
strings with 'http': 0
--- normal run:
would contact https://c2.example.invalid/x
--- under strace:
nothing to see here
```

Two techniques at once: the URL never appears in the file, and the program behaves differently when traced (strace, like a debugger, uses `ptrace`, so `TracerPid` is non-zero).

Counter-strategies for encoded strings:

- **Brute-force simple encodings**: single-byte XOR, ROT, base64 (tools like XORSearch and FLOSS do this automatically).
- **Find the decoding routine** (a loop with XOR near data references), then emulate it or break after it and read memory.
- **FLOSS** (FLARE Obfuscated String Solver) emulates decoding functions to recover strings.

A quick brute force over the stripped binary's read-only data:

```python
# file: xor_brute.py
import re, subprocess
out = subprocess.run(["objcopy", "-O", "binary", "--only-section=.rodata", "obf", "rodata.bin"], check=True)
data = open("rodata.bin", "rb").read()
for key in range(1, 256):
    decoded = bytes(b ^ key for b in data)
    for m in re.finditer(rb"https?://[\x21-\x7e]{4,}", decoded):
        print(f"key {key:#04x} at .rodata+{m.start():#x}: {m.group().decode()}")
```

```text
key 0x5a at .rodata+0x50: https://c2.example.invalid/x
```

## Packing

A **packer** compresses or encrypts the original program and adds a small stub that restores it in memory at run time. Signs: high entropy, few imports, few strings, odd section names (`UPX0`, `.vmp0`), a tiny code section with a large data section, an entry point in an unusual section.

Strategies:

- Identify the packer (DIE, `upx -t`); **UPX** unpacks with `upx -d` (unless deliberately damaged).
- **Generic unpacking**: run in the lab under a debugger, find the jump to the **original entry point** (OEP), often after a large decompression loop, and **dump** the process memory (x64dbg with Scylla on Windows; GDB `dump memory` on Linux), then fix imports.
- Analyse the memory image directly when unpacking cleanly is hard.

## Control-flow and code obfuscation

- **Control-flow flattening**: all blocks become cases of a big `switch` driven by a state variable, destroying the natural structure.
- **Opaque predicates**: conditions whose result is always the same but hard to prove (`if ((x*x + x) % 2 == 0)` is always true), adding fake branches.
- **Junk code and overlapping instructions** that confuse linear-sweep disassemblers.
- **Virtualisation** (VMProtect, Themida): code translated into bytecode for a custom VM, the hardest form.

Strategies: focus on **inputs and outputs** (trace with breakpoints on APIs), use symbolic execution or emulation (angr, Miasm, Triton) to simplify, deobfuscation plug-ins (D-810 for IDA), and accept that partial understanding is often enough.

## Anti-debugging and anti-VM

| Technique | Example | Counter |
|---|---|---|
| Debugger checks | `ptrace(PTRACE_TRACEME)`, `TracerPid`, `IsDebuggerPresent`, PEB flags | Patch the check, hook the API, set the return value in the debugger, hide-debugger plug-ins (ScyllaHide) |
| Timing | `rdtsc`, `clock_gettime` deltas | Avoid single-stepping across checks; patch comparisons |
| VM detection | MAC prefixes, DMI strings, CPUID hypervisor bit, VM tools processes | Harden the VM profile; patch checks |
| Sandbox evasion | Long sleeps, waiting for user activity, checking uptime | Accelerate sleeps (hook), simulate activity |
| Self-checksums | Hashing own code to detect patches/breakpoints | Hardware breakpoints, patch the checksum check |

## Common mistakes

- **Reversing the packer stub** in detail instead of getting past it.
- **Assuming a sample is benign** because it did nothing in a VM.
- **Single-stepping through timing checks.**
- **Trying to fully deobfuscate** when you only need the configuration or IOCs.

## Try it

A Windows sample has sections `.text` (small, entropy 7.9), `.rsrc` (large), imports only `kernel32!VirtualAlloc`, `VirtualProtect`, `LoadLibraryA` and `GetProcAddress`, and in a sandbox it sleeps for 30 minutes. What's your plan?

Possible answer: it's packed (high entropy, minimal imports for resolving APIs at runtime) and likely evades sandboxes by sleeping. In the lab: check DIE for a known packer; otherwise debug it, break on `VirtualAlloc`/`VirtualProtect` to catch the unpacked payload being written and made executable, follow to the OEP and dump it (fix imports with Scylla); hook or patch the sleep (or use a sandbox with sleep acceleration); then triage the unpacked payload normally and write YARA rules for both forms.

## Summary

- Encoded strings, packing, control-flow obfuscation and virtualisation hide logic; anti-debugging, anti-VM and sandbox evasion hide behaviour.
- Counter with brute force and emulation for strings, unpacking at the OEP, API-focused tracing and patching or hooking checks.
- Aim for what you need (behaviour, config, IOCs), not perfect deobfuscation.

## Key terms

- **Obfuscation:** Making code or data hard to understand.
- **Packer:** A tool that compresses or encrypts a program and restores it at run time.
- **Original entry point (OEP):** The real program's entry, reached after unpacking.
- **Control-flow flattening:** Rewriting code as a state machine to hide structure.
- **Opaque predicate:** A condition with a fixed but hard-to-prove result.
- **Anti-debugging:** Techniques that detect or hinder debuggers.
