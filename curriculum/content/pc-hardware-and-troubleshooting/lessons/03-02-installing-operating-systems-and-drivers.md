---
title: Installing operating systems and drivers
module: 3
position: 2
minutes: 30
objectives:
  - Create installation media and install Windows and Linux
  - Partition disks and choose file systems
  - Install, update and roll back drivers safely
skills: [desktop-support, pc-hardware-components]
sources:
  - title: "Microsoft: Download Windows 11 (Media Creation Tool)"
    url: https://www.microsoft.com/software-download/windows11
  - title: "Ubuntu: Install Ubuntu Desktop"
    url: https://ubuntu.com/tutorials/install-ubuntu-desktop
  - title: "Microsoft Learn: Windows 11 specifications and system requirements"
    url: https://www.microsoft.com/en-us/windows/windows-11-specifications
---

## Why this matters

Reinstalling an operating system is the "nuclear option" of troubleshooting and the first step for every new or reused PC. Doing it cleanly, with the right drivers and without losing anyone's data, is a core technician skill.

## Before you install

1. **Back up** user data (and verify the backup opens).
2. **Check requirements:** Windows 11 needs a 64-bit CPU on the supported list, 4 GB RAM, 64 GB storage, UEFI with Secure Boot, TPM 2.0.
3. **Licence:** most PCs have a digital licence tied to the hardware or a Microsoft account; organisations use volume licensing.
4. **Drivers:** download network (Wi-Fi/Ethernet) and storage drivers from the manufacturer's support page in case Windows lacks them.
5. **BitLocker:** suspend it or have the recovery key ready before firmware changes.

## Installation media

- **Windows:** Media Creation Tool creates a bootable USB (8 GB+), or download the ISO.
- **Linux:** download the ISO, **verify the checksum**, write it with Rufus, balenaEtcher, Ventoy or `dd`.

```text
sha256sum ubuntu-24.04-desktop-amd64.iso
# compare with the SHA256SUMS file from the official site
```

Boot from USB using the one-time boot menu.

## Installation types

| Type | Keeps | Use when |
| --- | --- | --- |
| **Clean install** | Nothing (wipe the disk) | New PC, malware, persistent problems |
| **In-place upgrade / repair install** | Apps, files, settings | Repair Windows without losing data (run setup.exe from within Windows) |
| **Reset this PC** | Optionally files | Quick Windows-based reinstall |
| **Image deployment** | — | Organisations deploy a standard image or use Windows Autopilot/Intune, MDT, or SCCM |
| **Dual boot** | Both OSs | Install Windows first, then Linux; each on its own partition |

## Partitions and file systems

A typical Windows UEFI disk: EFI System Partition (FAT32, ~100–260 MB), Microsoft Reserved, the Windows partition (**NTFS**), a recovery partition. Linux usually uses **ext4** (or Btrfs) plus the EFI partition. Removable drives: **exFAT** works on Windows, macOS and Linux; FAT32 is limited to 4 GB files.

## Drivers

Drivers let the OS use hardware. Order after installation:

1. **Windows Update** (installs most drivers automatically, including optional driver updates).
2. **Chipset, then storage, network, graphics, audio** from the PC/motherboard manufacturer or GPU vendor (NVIDIA, AMD, Intel).
3. Manufacturer update tools (Dell Command Update, Lenovo Vantage/System Update, HP Support Assistant) for business fleets.

When a driver update breaks something: Device Manager → device → Properties → Driver → **Roll Back Driver**, or uninstall the device and restart. For graphics, a clean install option or Display Driver Uninstaller in Safe Mode.

After installation: updates, antivirus (Microsoft Defender is built in), user accounts (standard user for daily work), BitLocker, restore user data, check Device Manager for unknown devices.

## Common mistakes

- **Not backing up** before "just reinstalling".
- **Installing to the wrong disk** when several are connected; disconnect other drives or check sizes carefully.
- **Downloading drivers from "driver updater" websites** that bundle adware.
- **Forgetting network drivers**, leaving a PC with no way to download the rest.

## Try it

1. A user's Windows is unstable, but they have many installed applications. What's the least disruptive reinstall?
2. A freshly installed PC shows "Unknown device" and no Wi-Fi. What do you do?

Possible answers: 1. An in-place upgrade (repair install) from the Windows ISO run within Windows, keeping apps and files (after a backup). 2. Connect with Ethernet or USB tethering, run Windows Update (including optional driver updates), or download the chipset and Wi-Fi driver from the manufacturer's support page on another PC and copy it by USB; then check Device Manager again.

## Summary

- Back up, check requirements and prepare drivers before installing.
- Make verified bootable media; choose clean, repair, reset or image deployment as appropriate.
- Know the standard partitions and file systems; install drivers from official sources and know how to roll them back.

## Key terms

- **Clean install:** Installing onto a wiped disk.
- **In-place upgrade:** Reinstalling Windows while keeping apps and files.
- **Checksum:** A hash used to verify a downloaded file.
- **NTFS / ext4 / exFAT:** File systems for Windows, Linux and removable drives.
- **Roll back driver:** Restore the previous driver version.
