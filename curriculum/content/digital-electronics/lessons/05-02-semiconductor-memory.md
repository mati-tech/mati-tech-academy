---
title: Semiconductor memory
module: 5
position: 2
minutes: 30
objectives:
  - Compare SRAM, DRAM, ROM and flash
  - Explain addressing and memory organisation
  - Calculate memory sizes
skills: [hardware-interfacing-hdl]
sources:
  - title: "Wikipedia: Static random-access memory"
    url: https://en.wikipedia.org/wiki/Static_random-access_memory
  - title: "Wikipedia: Dynamic random-access memory"
    url: https://en.wikipedia.org/wiki/Dynamic_random-access_memory
  - title: "Wikipedia: Flash memory"
    url: https://en.wikipedia.org/wiki/Flash_memory
---

## Why this matters

Every program lives in memory: firmware in flash, variables in SRAM, an operating system in DRAM. Choosing the right memory, reading its datasheet and knowing how addresses select a location are core skills for embedded and hardware engineers.

## Memory as an array

A memory is a grid of cells. An **address** of n bits selects one of 2ⁿ **words**, each m bits wide. Capacity = 2ⁿ × m bits. Inside, a **decoder** turns the address into one active word line, and the selected word's bits appear on the **data** lines. Control signals such as **chip select (CS)**, **write enable (WE)** and **output enable (OE)** say what to do.

```python
def capacity(address_bits, word_bits):
    words = 2 ** address_bits
    total_bits = words * word_bits
    return words, total_bits / 8

for name, a, w in [("Small EEPROM", 11, 8), ("SRAM chip", 17, 8), ("MCU flash (32-bit words)", 18, 32)]:
    words, size = capacity(a, w)
    print(f"{name:26} {a} address bits x {w}-bit words = {words:,} words = {size / 1024:,.0f} KiB")

needed_kib = 512
bits = (needed_kib * 1024 - 1).bit_length()
print(f"To address {needed_kib} KiB byte by byte you need {bits} address lines")

ram_base, ram_size = 0x2000_0000, 128 * 1024          # a typical ARM Cortex-M memory map
print(f"RAM 0x{ram_base:08X} - 0x{ram_base + ram_size - 1:08X}")
```

```text
Small EEPROM               11 address bits x 8-bit words = 2,048 words = 2 KiB
SRAM chip                  17 address bits x 8-bit words = 131,072 words = 128 KiB
MCU flash (32-bit words)   18 address bits x 32-bit words = 262,144 words = 1,024 KiB
To address 512 KiB byte by byte you need 19 address lines
RAM 0x20000000 - 0x2001FFFF
```

Larger memories are built from smaller chips: chips side by side widen the word; an address decoder choosing between chips adds depth. In a microcontroller, flash, SRAM and peripheral registers each occupy a region of one **memory map**, decoded from the address.

## Memory types

| Type | Volatile? | How a bit is stored | Typical use |
|---|---|---|---|
| SRAM | Yes | Flip-flop-like cell (6 transistors) | Caches, MCU RAM, FPGA block RAM |
| DRAM | Yes | Charge on a capacitor, refreshed every few ms | Main memory (DDR) in PCs and phones |
| ROM / mask ROM | No | Fixed at manufacture | Boot code |
| EEPROM | No | Floating-gate cells, byte-erasable | Small settings, calibration |
| Flash (NOR) | No | Floating-gate, erased in blocks | Firmware; can execute in place |
| Flash (NAND) | No | Dense floating-gate cells, pages and blocks | SSDs, SD cards, phone storage |

**Volatile** memory loses its contents without power. SRAM is fast and simple but uses more area per bit; DRAM is dense and cheap but needs **refresh** and a complex controller. Flash must be **erased** (to all 1s) in blocks before rewriting, and wears out after about 10³ to 10⁵ erase cycles, so file systems use **wear levelling**.

## Reading and writing

A simple asynchronous SRAM read: put the address on the bus, assert CS and OE, wait the **access time** (for example 10 ns), then read the data. A write: address and data on the bus, assert CS and WE. Modern memories are **synchronous** (DDR, QSPI flash), transferring data on clock edges, often in **bursts**.

## Common mistakes

- **Confusing bits and bytes** (a "64 Mbit" chip is 8 MB).
- **Writing to flash without erasing** the block first.
- **Wearing out flash or EEPROM** by writing a log entry every second to the same location.
- **Forgetting that SRAM and DRAM lose data** on power loss.
- **Mixing KB (1000) and KiB (1024).**

## Try it

A memory has 16 address lines and 16-bit words. What is its capacity in KiB? How many address lines does a 2 MiB byte-addressed flash need?

Possible answer: 2¹⁶ × 16 bits = 1 048 576 bits = 131 072 bytes = 128 KiB. 2 MiB = 2²¹ bytes, so 21 address lines.

## Summary

- Memory is 2ⁿ words of m bits selected by an n-bit address through a decoder.
- SRAM is fast and volatile; DRAM is dense and refreshed; flash and EEPROM keep data without power but must be erased and wear out.
- Memory maps and address decoding place each memory in the processor's address space.

## Key terms

- **Address:** A number selecting one memory location.
- **Word:** The group of bits stored at one address.
- **Volatile memory:** Memory that loses data without power.
- **Refresh:** Periodically rewriting DRAM cells before charge leaks away.
- **Access time:** Delay from a valid address to valid data.
- **Wear levelling:** Spreading writes across flash blocks to extend life.
