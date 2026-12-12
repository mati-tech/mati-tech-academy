---
title: BIOS, UEFI and the boot process
module: 3
position: 1
minutes: 25
objectives:
  - Describe each stage from power-on to the operating system login
  - Navigate UEFI firmware settings safely
  - Explain Secure Boot, TPM, GPT and MBR
skills: [pc-hardware-components, hardware-troubleshooting]
sources:
  - title: "Microsoft Learn: UEFI firmware"
    url: https://learn.microsoft.com/en-us/windows-hardware/design/device-experiences/oem-uefi
  - title: "Microsoft Learn: Secure Boot"
    url: https://learn.microsoft.com/en-us/windows-hardware/design/device-experiences/oem-secure-boot
  - title: "Microsoft Learn: Trusted Platform Module technology overview"
    url: https://learn.microsoft.com/en-us/windows/security/hardware-security/tpm/trusted-platform-module-overview
---

## Why this matters

When a PC "won't boot", the question is *where* in the boot process it stops. If you know the stages, a beep code, a black screen with a cursor and a spinning Windows logo each point you somewhere different.

## From power button to login

1. **Power on.** The PSU stabilises and sends "power good"; the CPU starts executing firmware from a chip on the motherboard.
2. **POST (power-on self-test).** The firmware checks the CPU, memory and graphics. Failures give **beep codes** or **debug LEDs** (CPU, DRAM, VGA, BOOT) on many boards.
3. **Firmware initialises devices** and reads its settings (stored in NVRAM; older boards used a CMOS chip powered by a coin battery, which also keeps the clock).
4. **Boot device selection.** The firmware follows the **boot order** (NVMe SSD, USB, network/PXE).
5. **Boot loader.** On UEFI systems, the firmware runs a boot loader file from the **EFI System Partition** (for example `\EFI\Microsoft\Boot\bootmgfw.efi`, or GRUB/shim on Linux).
6. **Operating system kernel** loads, then drivers and services, then the login screen.

## BIOS vs UEFI

| | Legacy BIOS | UEFI |
| --- | --- | --- |
| Era | 1980s–2010s | Modern standard |
| Partition table | **MBR**: max 2 TB disk, 4 primary partitions | **GPT**: huge disks, 128 partitions, backup header |
| Boot | Boot sector code | Boot loader files on the EFI System Partition |
| Features | Text menus | Mouse-driven setup, **Secure Boot**, network stack, faster boot |

Windows 11 requires UEFI, Secure Boot capability and **TPM 2.0**. "CSM" (Compatibility Support Module) lets UEFI boot old MBR disks; modern systems disable or remove it.

## Firmware settings you'll touch

Enter setup with a key at power-on (**Del**, **F2**, **F10**, **F12** for the boot menu; varies by manufacturer), or from Windows: Settings → System → Recovery → Advanced startup → UEFI Firmware Settings.

- **Boot order and one-time boot menu** (for installing from USB).
- **Secure Boot:** only boot loaders signed with trusted keys run, blocking bootkits. Keep it on.
- **TPM / fTPM / PTT:** a chip (or firmware module) that stores keys securely; used by **BitLocker** and Windows Hello.
- **XMP/EXPO:** run memory at its rated speed.
- **Virtualization (VT-x/AMD-V):** needed for Hyper-V, WSL2, Docker, VMs.
- **Supervisor password:** stops users changing settings or booting from USB.
- **Firmware updates:** fix bugs and security issues; use the vendor's tool, don't interrupt power. Many boards have **BIOS Flashback** for recovery.

**Resetting settings:** "Load optimized defaults" in setup, or the **Clear CMOS** jumper/button on the motherboard (after a bad overclock or forgotten setup password on a desktop).

## Common mistakes

- **Switching between AHCI and RAID/RST storage modes** after Windows is installed: Windows then can't find its disk (INACCESSIBLE_BOOT_DEVICE).
- **Turning Secure Boot off** to "fix" a problem and leaving it off.
- **Clearing the TPM** on a BitLocker-encrypted PC without the recovery key.
- **Flashing firmware during a storm** or on a laptop without the charger.

## Try it

1. A PC powers on, fans spin, but nothing appears on screen and the DRAM debug LED stays lit. Where in the boot process is it stuck, and what do you check?
2. You need to install Linux from a USB stick. Which firmware settings might you use?

Possible answers: 1. It's failing POST at memory initialisation: reseat the RAM, try one module at a time in the recommended slot, disable XMP, check compatibility (QVL), clear CMOS. 2. The one-time boot menu (F12 or similar) to boot the USB; keep Secure Boot on if the distribution supports it (Ubuntu, Fedora do via shim), otherwise temporarily disable it; ensure UEFI mode, not CSM.

## Summary

- Boot stages: power, POST, firmware initialisation, boot device, boot loader, kernel, login.
- UEFI with GPT replaces BIOS with MBR; Secure Boot and TPM protect the boot chain and keys.
- Know the setup keys, boot menu, defaults and Clear CMOS; change storage modes and TPM settings carefully.

## Key terms

- **POST:** Power-on self-test.
- **UEFI:** Modern firmware interface replacing BIOS.
- **GPT / MBR:** Partition table formats.
- **Secure Boot:** Firmware feature allowing only signed boot loaders.
- **TPM:** Chip that stores cryptographic keys securely.
