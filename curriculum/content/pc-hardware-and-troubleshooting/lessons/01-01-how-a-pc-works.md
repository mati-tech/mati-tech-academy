---
title: How a PC works
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Name the main components of a computer and what each does
  - Follow what happens from pressing the power button to the desktop
  - Recognise desktop, laptop, all-in-one and mini PC form factors
skills: [pc-hardware-components]
sources:
  - title: "CompTIA A+ Core 1 (220-1201) exam objectives"
    url: https://www.comptia.org/certifications/a
  - title: "Intel: How a computer works (glossary)"
    url: https://www.intel.com/content/www/us/en/support/topics/glossary.html
---

## Why this matters

Every IT support job starts with hardware: a computer that won't turn on, is slow, overheats or needs more storage. If you know what each part does and how they work together, problems that look mysterious become a short list of suspects. It also saves money: many "old, slow" computers only need a cheap upgrade.

## The main components

| Component | What it does | Analogy |
| --- | --- | --- |
| **CPU** (processor) | Executes program instructions | The worker |
| **RAM** (memory) | Holds programs and data currently in use; cleared when power goes off | The desk the worker uses |
| **Storage** (SSD or HDD) | Keeps files, programs and the OS permanently | The filing cabinet |
| **Motherboard** | Connects everything; has the chipset, firmware, slots and ports | The building and its corridors |
| **Power supply (PSU)** | Converts mains AC to the low-voltage DC parts need | The power station |
| **GPU** (graphics) | Draws the image on screen; built into many CPUs or a separate card | The artist |
| **Cooling** | Fans, heatsinks, sometimes liquid, to remove heat | Air conditioning |
| **Case** | Holds and protects parts, guides airflow | The house |
| **Network adapter** | Wired (Ethernet) or wireless (Wi-Fi) connection | The post office |
| **Firmware (UEFI/BIOS)** | Small program on the motherboard that starts the hardware | The building manager who opens the doors |

Peripherals (keyboard, mouse, monitor, printer, webcam) connect through ports.

## From power button to desktop

1. **Power on:** the PSU starts and sends a "power good" signal.
2. **Firmware runs:** the UEFI (or older BIOS) initialises the CPU, memory and devices.
3. **POST** (power-on self-test): basic hardware checks. Problems produce beep codes, LED codes or messages.
4. **Boot device:** firmware finds a bootable drive according to the boot order.
5. **Boot loader** (Windows Boot Manager, GRUB) loads the operating system kernel.
6. **Operating system** loads drivers, services and finally the login screen.

When a computer "doesn't work", find **which step fails**: no fans (power), fans but no image (POST/memory/graphics), "no boot device" (storage/boot order), crash while loading (drivers/OS).

## Form factors

- **Tower desktop:** easy to upgrade and repair; best value per performance.
- **Small form factor / mini PC:** compact office machines; fewer upgrade options.
- **All-in-one:** computer built into the monitor; tidy, but harder to repair.
- **Laptop:** portable with battery; parts often soldered (RAM, sometimes storage).
- **Workstation / server:** more memory, ECC RAM, redundant power, remote management.

## Speed: what makes a computer feel fast?

For everyday use, the order of impact is usually: **an SSD instead of a hard drive** (huge difference), **enough RAM** (8 GB minimum, 16 GB comfortable for Windows 11 today), then the CPU. A five-year-old computer with an SSD and 16 GB often feels faster than a new cheap one with a hard drive.

## Common mistakes

- **Confusing RAM and storage** ("I have 512 GB of memory").
- **Replacing a whole computer** when a cheap SSD or RAM upgrade would do.
- **Opening a computer while it's plugged in.**
- **Ignoring dust**, which causes overheating and slowness.

## Try it

1. A computer's fans spin but the screen stays black and it beeps three times. Which step of the start-up process is failing?
2. A user's laptop with a hard drive takes 4 minutes to start. What upgrade would you suggest first?

Possible answers: 1. POST: the firmware found a hardware problem before booting; three beeps often indicate memory (check the motherboard's beep code table), so reseat or test the RAM. 2. Replace the hard drive with an SSD (cloning the existing system or reinstalling); boot time typically drops to well under a minute.

## Summary

- CPU executes, RAM holds work in progress, storage keeps data, the motherboard connects, the PSU powers, cooling removes heat, firmware starts it all.
- Start-up: power → firmware → POST → boot device → boot loader → OS. Find the failing step.
- SSD and enough RAM make the biggest everyday difference.

## Key terms

- **CPU:** Central processing unit, executes instructions.
- **RAM:** Volatile working memory.
- **POST:** Power-on self-test run by firmware.
- **UEFI / BIOS:** Firmware that starts the hardware and loads the boot loader.
- **Form factor:** The size and shape standard of a device or part.
