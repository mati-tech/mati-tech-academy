---
title: "Inside the box: CPU, memory, storage"
module: 1
position: 2
minutes: 20
objectives:
  - Explain the role of the CPU, RAM and storage
  - Explain why RAM is fast but forgets, and storage is slower but keeps data
  - Find the processor, memory and storage of your own computer
skills: [computer-hardware-basics]
sources:
  - title: "Wikipedia: Central processing unit"
    url: https://en.wikipedia.org/wiki/Central_processing_unit
  - title: "Wikipedia: Computer data storage"
    url: https://en.wikipedia.org/wiki/Computer_data_storage
---

## Why this matters

When a computer feels slow, when a game won't install, or when you choose a new laptop, the answer almost always comes down to three parts: the **processor**, the **memory** and the **storage**. Once you know what each one does, product specifications stop being a wall of numbers.

## The three main parts

### The CPU: the part that thinks

The **CPU** (central processing unit), or **processor**, carries out the instructions of programs: it adds numbers, compares them, and decides what to do next. Two numbers describe it:

- **Cores:** a modern CPU contains several cores, and each core can work on its own task. More cores help when you run many programs at once.
- **Clock speed:** measured in **gigahertz (GHz)**. One gigahertz is one billion cycles per second. A higher clock speed means each core works through instructions faster, but cores from different generations are not directly comparable by GHz alone.

Many computers also have a **GPU** (graphics processing unit), a processor specialised in drawing images and doing many small calculations in parallel.

### RAM: the desk you work on

**RAM** (random access memory) holds the programs and data you are using **right now**. The CPU can read and write RAM very quickly, in billionths of a second.

RAM is **volatile**: it loses everything when the power goes off. That is why unsaved work disappears if your laptop's battery dies.

### Storage: the filing cabinet

**Storage** keeps your files, apps and the operating system even when the computer is off. It is **non-volatile**. There are two common kinds:

- **SSD** (solid-state drive): no moving parts, fast, used in most new laptops.
- **HDD** (hard disk drive): spinning magnetic disks, slower, but cheap for large amounts of data.

Storage is much slower than RAM, but it is far cheaper per byte, so computers have much more of it.

> [!TIP]
> A useful picture: **storage** is a filing cabinet, **RAM** is your desk, and the **CPU** is you. To work on a document you take it out of the cabinet and put it on the desk. A bigger desk lets you have more documents open at once; it doesn't make you think faster.

### What connects them

All these parts plug into the **motherboard**, the main circuit board that carries data between them, and the **power supply** or battery feeds them electricity.

## Example: opening a photo

1. You double-click a photo. The photo file is on the **SSD**.
2. The operating system copies the photo viewer program and the photo into **RAM**.
3. The **CPU** (with help from the GPU) decodes the photo and draws it on the screen.
4. If you edit and save it, the new version is written back to the **SSD**. Until you save, the changes exist only in RAM.

## Try it: find your own specs

| System | Processor and memory | Storage |
| --- | --- | --- |
| Windows 11 | Settings → System → About | Settings → System → Storage |
| macOS | Apple menu → About This Mac | System Settings → General → Storage |
| Linux | Run `lscpu` and `free -h` in a terminal | Run `df -h` in a terminal |

Write down your processor's name, how much RAM you have, and how big your storage is.

## Summary

- The CPU runs program instructions; cores and clock speed describe how much work it can do.
- RAM holds what you are using right now. It is fast but volatile.
- Storage (SSD or HDD) keeps files when the power is off. It is slower but cheaper and larger.
- Unsaved work lives only in RAM, so save often.

## Key terms

- **CPU:** The processor that carries out program instructions.
- **Core:** One independent processing unit inside a CPU.
- **RAM:** Fast working memory that is cleared when the power goes off.
- **Volatile:** Losing its contents without power.
- **SSD:** Storage with no moving parts that keeps data without power.
- **Motherboard:** The main circuit board that connects all the parts.
