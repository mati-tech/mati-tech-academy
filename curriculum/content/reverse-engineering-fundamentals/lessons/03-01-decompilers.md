---
title: Decompilers
module: 3
position: 1
minutes: 35
objectives:
  - Use Ghidra to decompile functions
  - Rename and retype to improve output
  - Know the limits of decompilers
skills: [binary-static-analysis]
sources:
  - title: "Ghidra (NSA): downloads and documentation"
    url: https://ghidra-sre.org/
  - title: "Ghidra GitHub repository"
    url: https://github.com/NationalSecurityAgency/ghidra
  - title: "Dogbolt decompiler explorer"
    url: https://dogbolt.org/
---

## Why this matters

Reading thousands of lines of assembly is slow. A **decompiler** lifts machine code to C-like pseudocode, turning hours of work into minutes. But decompiler output is a **hypothesis**, not source code: it guesses types, variables and structure, and it can be wrong. Skilled analysts use decompilers interactively, correcting them until the output tells the truth.

## How decompilers work

1. **Disassemble** and build control-flow graphs.
2. **Lift** instructions to an intermediate representation (Ghidra's P-code).
3. **Analyse data flow**: which values flow where, eliminating register shuffling.
4. **Recover types** from usage (pointer arithmetic, calls to known library functions with known signatures).
5. **Structure** control flow into `if`, `while`, `switch` (and `goto` when that fails).

Popular tools: **Ghidra** (free, open source, from the NSA), IDA Pro with Hex-Rays (commercial, an industry standard), Binary Ninja (commercial), and radare2/rizin with plug-ins (open source). Dogbolt shows several decompilers' output side by side.

## A Ghidra workflow

1. Create a project and **import** the binary; accept auto-analysis (defaults are good).
2. Use the **Symbol Tree** and **Defined Strings** window; double-click an interesting string ("Licence accepted") and follow its **cross-references** (XREFs) to the code that uses it.
3. In the **Decompile** window, read the function. For the stripped crackme, Ghidra names it something like `FUN_00101189` with variables like `iVar1`, `lVar2` and `param_1`.
4. **Improve** the output iteratively:
   - Rename functions and variables (`L`): `FUN_00101189` → `main`, `param_2` → `argv`.
   - Retype (`Ctrl+L`): `param_2` → `char **`, so `*(long *)(param_2 + 8)` becomes `argv[1]`.
   - Edit the function signature so callers are decompiled correctly too.
   - Create structures (lesson 3.2) and apply them to pointers.
   - Add comments with your findings.
5. Use **Function Graph** to see the CFG, and **References** to find callers.
6. Save often: the project database is your notes.

After a few renames and one retype, the crackme's main reads very close to the original: a length check, a loop over eight characters with the range test, `uVar = uVar * 31 + c`, and the comparison of `uVar % 977` with 123.

## Limits of decompilers

- **Types are guesses**: `int` versus `unsigned`, `char *` versus byte arrays, structure layouts.
- **Optimised code** produces odd constructs: merged variables, strength-reduced arithmetic (lesson 3.3), inlined functions.
- **Obfuscation** (control-flow flattening, opaque predicates, junk code) breaks structuring (lesson 5.3).
- **Indirect calls and jumps** (virtual methods, function pointers, jump tables) may not be resolved.
- **Wrong calling conventions** produce missing or extra parameters.
- **C++, Go, Rust and Swift** binaries come with runtime structures (vtables, Go's runtime metadata) that need plug-ins or extra work.

When output looks suspicious, **check the disassembly** and verify dynamically (module 4).

## Common mistakes

- **Treating pseudocode as source** without verification.
- **Not renaming anything**, leaving `FUN_` and `uVar` everywhere.
- **Fixing types locally** but not in the function signature, so callers stay wrong.
- **Analysing a function in isolation** without its callers and cross-references.

## Try it

You open a stripped binary in Ghidra and want to find the code that sends data to a server. Describe an efficient approach.

Possible answer: check imports (`connect`, `send`, `SSL_write`, `curl_easy_perform` or `WSASend` on Windows) and strings (URLs, hostnames, user agents, HTTP headers); follow cross-references from those imports or strings to the calling functions; rename and retype as you go (socket descriptors, buffers, lengths); then walk up the call graph to see where the data comes from, and confirm by breaking on the network function in a debugger inside an isolated VM.

## Summary

- Decompilers lift machine code to C-like pseudocode through disassembly, data-flow analysis, type recovery and structuring.
- Use them interactively: follow strings and cross-references, rename, retype, define structures and comment.
- Decompiler output is a hypothesis; check disassembly and verify dynamically, especially with optimised or obfuscated code.

## Key terms

- **Decompiler:** A tool producing high-level pseudocode from machine code.
- **Intermediate representation:** A tool's internal, architecture-neutral form of code (P-code in Ghidra).
- **Cross-reference (XREF):** A record of where an address is used.
- **Type recovery:** Inferring variable and structure types from usage.
- **Structuring:** Turning a CFG into if/while/switch constructs.
