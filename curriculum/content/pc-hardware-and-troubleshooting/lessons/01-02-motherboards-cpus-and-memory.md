---
title: Motherboards, CPUs and memory
module: 1
position: 2
minutes: 35
objectives:
  - Match CPUs to sockets and chipsets
  - Choose compatible RAM by type, speed, capacity and channels
  - Read motherboard specifications for slots, ports and expansion
skills: [pc-hardware-components]
sources:
  - title: "Intel ARK: processor specifications"
    url: https://ark.intel.com/
  - title: "AMD: processor specifications"
    url: https://www.amd.com/en/products/specifications/processors.html
  - title: "PCPartPicker (compatibility checking)"
    url: https://pcpartpicker.com/
---

## Why this matters

Buying a part that doesn't fit is the most common upgrade mistake: DDR4 memory for a DDR5 board, a CPU for the wrong socket, an NVMe drive in a slot that only supports SATA. Knowing how to read specifications prevents wasted money and failed builds.

## The CPU

Key specifications:

- **Cores and threads:** more cores help with multitasking, video editing, compiling and virtual machines.
- **Clock speed (GHz)** and **boost** speed; newer generations do more per clock, so compare within a generation or use benchmarks.
- **Cache:** small, very fast memory on the CPU.
- **Integrated graphics:** many Intel CPUs and AMD "G" models include a GPU, enough for office work (no separate graphics card needed).
- **TDP / power:** affects cooling and laptop battery life.
- **Socket:** the physical connector. CPUs only fit compatible sockets: for example Intel LGA 1700 (12th–14th generation), Intel LGA 1851 (Core Ultra 200S), AMD AM4 (Ryzen 1000–5000), AMD AM5 (Ryzen 7000 and later).

Socket fit isn't enough: the motherboard's **chipset and firmware** must support that CPU (sometimes a firmware update is needed first). Always check the motherboard maker's **CPU support list**.

## The motherboard

- **Form factor:** ATX (full size), micro-ATX, mini-ITX; must fit the case.
- **Chipset:** determines features (number of USB/SATA ports, PCIe lanes, overclocking).
- **RAM slots:** type (DDR4 or DDR5) and number (2 or 4), maximum capacity.
- **Expansion slots:** PCIe x16 (graphics card), x1/x4 (network, capture cards).
- **M.2 slots:** for NVMe SSDs (check whether each supports NVMe, SATA or both, and PCIe generation).
- **SATA ports** for 2.5"/3.5" drives and optical drives.
- **Rear I/O:** USB-A/USB-C, video outputs (for integrated graphics), Ethernet, audio, Wi-Fi antennas.
- **Headers:** front-panel power button and LEDs, front USB and audio, fans, RGB.

## Memory (RAM)

- **Type:** DDR4 and DDR5 aren't interchangeable (different notches and voltages). Laptops use **SO-DIMM** modules; desktops use full-size **DIMM**s.
- **Capacity:** 8 GB minimum for Windows 11, **16 GB** recommended for most users, 32 GB+ for heavy work (VMs, video editing, development with containers).
- **Speed:** given in MT/s (often written as MHz), for example DDR4-3200 or DDR5-5600, with timings (CL). Faster RAM helps a bit, especially with integrated graphics; the motherboard and CPU set the supported speeds.
- **Channels:** install matching modules in pairs (2 × 8 GB rather than 1 × 16 GB) in the slots the manual specifies (often A2 and B2) for dual-channel bandwidth.
- **XMP/EXPO:** profiles in firmware that enable the rated speed; otherwise RAM runs at a slower default.
- **ECC** memory corrects errors; used in servers and workstations.

Check what's installed with Task Manager (Performance → Memory), CPU-Z, or on Linux:

```bash
sudo dmidecode -t memory | grep -E "Size|Type:|Speed" | sort | uniq -c
lscpu | grep -E "Model name|Socket|Core|Thread"
```

## Units: why a "1 TB" drive shows as "931 GB"

```python
for name, size_bytes in [("16 GB RAM (binary)", 16 * 2**30), ("1 TB SSD", 10**12), ("500 GB SSD", 500 * 10**9)]:
    print(f"{name:20s} = {size_bytes:>16,d} bytes = {size_bytes / 2**30:8.1f} GiB = {size_bytes / 10**9:8.1f} GB")
```

```text
16 GB RAM (binary)   =   17,179,869,184 bytes =     16.0 GiB =     17.2 GB
1 TB SSD             = 1,000,000,000,000 bytes =    931.3 GiB =   1000.0 GB
500 GB SSD           =  500,000,000,000 bytes =    465.7 GiB =    500.0 GB
```

Storage makers use decimal gigabytes (10⁹ bytes); Windows shows binary gibibytes (2³⁰) but labels them "GB", so a 1 TB drive shows as about 931 "GB". Nothing is missing. (RAM is the other way round: a "16 GB" module really holds 16 GiB; Windows may show slightly less "usable" because integrated graphics and firmware reserve some.)

## Common mistakes

- **Wrong RAM type** (DDR4 vs DDR5) or desktop RAM for a laptop.
- **CPU fits the socket but isn't supported** by the board's firmware.
- **Single RAM module**, halving memory bandwidth.
- **Forgetting XMP/EXPO**, so RAM runs slower than paid for.

## Try it

1. A user has a motherboard with an AM4 socket and DDR4 slots. Can they install a Ryzen 7 7700X? Why or why not?
2. A laptop has one 8 GB SO-DIMM and one empty slot. What upgrade would you recommend for a user who runs many browser tabs and Teams?

Possible answers: 1. No: the 7700X uses the AM5 socket and DDR5 memory; they'd need a new motherboard and RAM (or choose an AM4 CPU such as a Ryzen 5000 series, after checking the board's support list). 2. Add a matching 8 GB SO-DIMM (same type and speed, for example DDR4-3200) for 16 GB in dual-channel, after confirming the laptop's maximum supported memory.

## Summary

- CPUs must match the socket and be supported by the motherboard's chipset and firmware.
- Motherboards define form factor, RAM type, expansion slots, M.2 and SATA support and ports.
- RAM: matching type (DDR4/DDR5, DIMM/SO-DIMM), enough capacity (16 GB typical), pairs for dual-channel, XMP/EXPO for rated speed.
- Storage is sold in decimal units, Windows reports binary units.

## Key terms

- **Socket:** The CPU's connector on the motherboard.
- **Chipset:** Motherboard component that controls features and connections.
- **DIMM / SO-DIMM:** Desktop / laptop memory modules.
- **Dual-channel:** Using two memory channels for more bandwidth.
- **XMP / EXPO:** Memory profiles for rated speeds.
- **PCIe:** The expansion bus for graphics cards, NVMe drives and adapters.
