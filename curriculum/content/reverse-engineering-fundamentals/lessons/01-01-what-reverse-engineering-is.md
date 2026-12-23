---
title: What reverse engineering is
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe uses of reverse engineering
  - Explain legal and ethical limits
  - Set up a safe workflow
skills: [binary-static-analysis]
sources:
  - title: "Wikipedia: Reverse engineering"
    url: https://en.wikipedia.org/wiki/Reverse_engineering
  - title: "EU Directive 2009/24/EC on the legal protection of computer programs (Article 6, decompilation)"
    url: https://eur-lex.europa.eu/eli/dir/2009/24/oj
  - title: "Electronic Frontier Foundation: Coders' rights project — reverse engineering FAQ"
    url: https://www.eff.org/issues/coders/reverse-engineering-faq
---

## Why this matters

Most software you run arrives as compiled machine code, without source. **Reverse engineering** (RE) is the skill of working out what such code does and how. Defenders use it to analyse malware and write detections, security researchers to find and fix vulnerabilities, developers to debug third-party libraries and achieve interoperability, and archivists to keep old file formats readable.

## What RE involves

Reverse engineering software means moving from a lower level of abstraction back up:

```text
machine code  →  assembly  →  control flow and data structures  →  pseudocode  →  understanding of behaviour and intent
```

Two complementary approaches run through this course:

- **Static analysis**: examine the file without running it: format, strings, imports, disassembly, decompilation.
- **Dynamic analysis**: run it in a controlled environment and observe: debuggers, tracers, network and file monitoring.

Good analysts alternate: a static hypothesis ("this function decrypts the config") is confirmed dynamically (break there and look at memory), which suggests the next static question.

## Legal and ethical limits

Laws differ by country, and this isn't legal advice, but common principles:

- **Copyright and licences**: many end-user licences prohibit reverse engineering. Some laws (for example the EU Software Directive, Article 6) allow decompilation for **interoperability** under conditions; the Russian Civil Code (Article 1280) has a similar interoperability provision. US law has fair-use and DMCA exemptions for security research and interoperability, with limits.
- **Anti-circumvention**: bypassing copy protection or DRM may be illegal even when the analysis itself is allowed.
- **Computer misuse**: analysing a file you lawfully have is different from attacking someone else's systems; never test against systems you don't own or have permission to test.
- **Malware**: keep samples contained, never redistribute them carelessly, and follow your organisation's rules.
- **Disclosure**: report vulnerabilities to vendors responsibly (lesson 6.2).

In this course you analyse **programs you compile yourself**, public training challenges ("crackmes" intended for practice) and safely handled samples. When in doubt about real-world work, ask your organisation's legal team.

## A safe workflow

- Work in a **disposable virtual machine** with snapshots, separate from your daily system.
- For anything untrusted: **no network** (or a simulated one, such as INetSim), no shared folders, no clipboard sharing.
- Keep samples in password-protected archives (the convention is the password `infected`) with hashes recorded.
- Keep **notes**: addresses, hypotheses, renamed functions, and what you confirmed. RE is detective work; notes make it reproducible.

## Common mistakes

- **Running unknown binaries on your main machine.**
- **Diving into disassembly first** instead of triaging (strings, imports, behaviour).
- **Trying to understand every instruction**: focus on the questions that matter.
- **Ignoring licences and laws.**
- **Not writing anything down.**

## Try it

A colleague wants to understand why a closed-source library crashes when your company's application passes certain input, and to build a compatible replacement. What are the legitimate goals, and what precautions apply?

Possible answer: debugging and interoperability are common legitimate goals; check the licence and local law (interoperability exceptions often require that the information isn't otherwise available and is used only for that purpose), ask the vendor first if possible, document the purpose, avoid copying the library's code into the replacement (write it from a specification: "clean-room" style), and analyse only the copy you're licensed to use.

## Summary

- Reverse engineering recovers behaviour and structure from compiled code for defence, research, debugging and interoperability.
- Static and dynamic analysis complement each other; alternate between hypotheses and confirmation.
- Respect licences and laws, work only on programs you may analyse, and use isolated, documented workflows.

## Key terms

- **Reverse engineering:** Recovering design and behaviour from a finished product.
- **Static analysis:** Analysis without executing the program.
- **Dynamic analysis:** Analysis by running and observing the program.
- **Interoperability:** Making independent programs work together.
- **Crackme:** A program created as a reverse engineering practice challenge.
