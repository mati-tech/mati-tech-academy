---
title: Firmware and mobile apps
module: 6
position: 1
minutes: 30
objectives:
  - Extract and analyse firmware images
  - Decompile Android apps
  - Know platform-specific tools
skills: [binary-static-analysis]
sources:
  - title: "binwalk"
    url: https://github.com/ReFirmLabs/binwalk
  - title: "jadx: Dex to Java decompiler"
    url: https://github.com/skylot/jadx
  - title: "OWASP Mobile Application Security Testing Guide"
    url: https://mas.owasp.org/MASTG/
---

## Why this matters

Routers, cameras, industrial controllers, cars and medical devices run **firmware**; billions of people run **mobile apps**. Both are common targets for security assessments and interoperability work, and both bring their own formats, architectures (ARM, MIPS, RISC-V) and tools. The core skills from this course carry over; the packaging differs.

## Firmware: getting the image

- **Download** it from the vendor's support site (the easiest and most common route).
- **Capture** an update over the network, or extract it from the update app.
- **Read the flash chip** directly with a programmer (CH341A, a SOIC clip) or via debug interfaces such as **UART** (serial console) and **JTAG/SWD**, on hardware you own.

## Firmware: unpacking

Firmware images are usually containers: a bootloader, a compressed kernel and a filesystem (SquashFS, JFFS2, UBIFS, CramFS), sometimes encrypted.

1. `binwalk image.bin` scans for known signatures (headers of compression formats and filesystems); `binwalk -e` extracts; `binwalk -E` plots entropy (flat high entropy across the whole image suggests encryption).
2. Mount or extract the filesystem (`unsquashfs`) and explore: `/etc` (startup scripts, passwords, certificates), web server roots, custom binaries in `/usr/bin` or `/sbin`.
3. Identify the architecture (`file` on binaries: ARM, MIPS big- or little-endian) and analyse with Ghidra (which supports many architectures).
4. **Emulate** where possible: run single binaries with `qemu-user` (`qemu-mipsel -L ./rootfs ./rootfs/usr/sbin/httpd`), or whole systems with tools like FirmAE.

Typical findings: hard-coded credentials and keys, command injection in web interfaces (user input passed to `system()`), outdated components with known CVEs, and debug services left enabled.

## Bare-metal firmware

Microcontroller firmware (no OS) is a raw binary: you need the **load address** and the chip's memory map (from its datasheet) to analyse it in Ghidra. Vector tables at the start (ARM Cortex-M: initial stack pointer, then reset handler address) help find the base address, and peripheral register addresses reveal what code does (writing to the UART data register means printing).

## Android apps

An APK is a ZIP containing `classes.dex` (Dalvik bytecode), `AndroidManifest.xml` (binary XML), resources and possibly native libraries (`lib/arm64-v8a/*.so`).

- **jadx** decompiles DEX to readable Java, usually very close to the source (bytecode keeps much more information than machine code).
- **apktool** decodes resources and the manifest and can rebuild modified APKs (which then need re-signing).
- Check the manifest for exported components and permissions, then look for hard-coded secrets, insecure storage, weak TLS validation and debug flags.
- Native `.so` libraries are ELF files: use Ghidra.
- Obfuscators (R8/ProGuard) rename classes to `a.b.c`, but logic stays visible.
- Dynamic analysis: Frida on a test device or emulator (hooking Java methods), objection, and an intercepting proxy for network traffic (apps may use certificate pinning, which testers bypass in their own test environments with Frida scripts).

## iOS apps

IPA files contain Mach-O binaries (often encrypted with FairPlay when downloaded from the App Store; testers analyse builds from developers or decrypt on test devices they control). Tools: class-dump for Objective-C metadata, Ghidra/Hopper/IDA for code, Frida for dynamic analysis. Swift binaries need extra effort for name demangling and metadata.

## Common mistakes

- **Analysing firmware binaries with the wrong architecture or endianness.**
- **Ignoring startup scripts and configuration**, where many issues are.
- **Treating jadx output as certain** where obfuscation or decompiler errors exist.
- **Testing devices or apps you aren't authorised to test** (including other users' accounts).

## Try it

You have a home router's firmware image from the vendor site. Describe a first-day plan.

Possible answer: hash and record the image; `binwalk` and `binwalk -E` to identify components and check for encryption; extract the SquashFS root; review `/etc` (init scripts, `passwd`/`shadow`, keys and certificates), the web server's CGI binaries and scripts, and versions of BusyBox, OpenSSL and the web server against CVE databases; identify the CPU (`file`); load the main CGI binary into Ghidra and search for `system`/`popen` calls with user-controlled input; then try emulating the web server with qemu-user or FirmAE for dynamic testing.

## Summary

- Firmware: obtain the image, unpack with binwalk and filesystem tools, identify architecture, analyse and emulate.
- Bare-metal firmware needs the load address and memory map; peripheral addresses reveal behaviour.
- Android apps decompile well with jadx and apktool; native libraries and iOS apps need binary RE and Frida.

## Key terms

- **Firmware:** Software embedded in a device.
- **UART / JTAG:** Hardware serial console and debug interfaces.
- **SquashFS:** A compressed read-only filesystem common in firmware.
- **APK / DEX:** Android package and Dalvik bytecode.
- **Certificate pinning:** An app accepting only specific server certificates.
- **qemu-user:** Emulation of single foreign-architecture programs.
