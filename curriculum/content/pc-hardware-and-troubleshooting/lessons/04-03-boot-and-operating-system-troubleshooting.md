---
title: Boot and operating system troubleshooting
module: 4
position: 3
minutes: 30
objectives:
  - Use Windows Recovery Environment, Safe Mode and System Restore
  - Repair system files and boot configuration
  - Diagnose blue screens, slow performance and application crashes
skills: [hardware-troubleshooting, desktop-support]
sources:
  - title: "Microsoft Learn: Windows Recovery Environment (Windows RE)"
    url: https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/windows-recovery-environment--windows-re--technical-reference
  - title: "Microsoft Support: Use the System File Checker tool"
    url: https://support.microsoft.com/en-us/topic/use-the-system-file-checker-tool-to-repair-missing-or-corrupted-system-files-79aa86cb-ca52-166a-92a3-966e85d4094e
  - title: "Microsoft Learn: Bug check code reference"
    url: https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/bug-check-code-reference2
---

## Why this matters

Most "broken" PCs have working hardware and a damaged or misconfigured operating system: a bad update, a corrupt driver, a full disk. Windows includes powerful repair tools; knowing them avoids unnecessary reinstalls.

## Windows Recovery Environment (WinRE)

WinRE starts automatically after two failed boots, or from Settings → System → Recovery → Advanced startup (or Shift + Restart, or booting from installation USB → Repair your computer). Options under **Troubleshoot → Advanced options**:

| Tool | Use |
| --- | --- |
| **Startup Repair** | Automatically fixes common boot problems |
| **Uninstall Updates** | Remove the latest quality or feature update that broke booting |
| **System Restore** | Roll system files, drivers and registry back to a restore point (keeps personal files) |
| **Startup Settings → Safe Mode** | Boot with minimal drivers and services |
| **Command Prompt** | Manual repairs |
| **System Image Recovery / Reset this PC** | Restore an image or reinstall |

## Safe Mode and clean boot

- **Safe Mode** loads only essential drivers: if the problem disappears, a driver or startup program is the cause. Uninstall the recent driver or software there.
- **Clean boot** (`msconfig` → hide Microsoft services, disable the rest; Task Manager → Startup apps) isolates third-party software conflicts by re-enabling half at a time.

## Repair commands

```text
sfc /scannow                                   # repair protected system files
DISM /Online /Cleanup-Image /RestoreHealth     # repair the Windows component store (run before sfc if sfc fails)
chkdsk C: /f                                   # fix file system errors (on next restart)
bootrec /fixmbr  /fixboot  /rebuildbcd          # legacy boot repair from WinRE
bcdboot C:\Windows /s S: /f UEFI               # recreate UEFI boot files on the EFI partition (S:)
```

## Blue screens (stop errors)

Note the **stop code** (or scan the QR code) and the failing driver file if shown (for example `nvlddmkm.sys` = NVIDIA graphics driver). Common codes:

| Stop code | Usual cause |
| --- | --- |
| `IRQL_NOT_LESS_OR_EQUAL`, `DRIVER_IRQL_NOT_LESS_OR_EQUAL` | Faulty driver or RAM |
| `MEMORY_MANAGEMENT` | RAM or driver |
| `INACCESSIBLE_BOOT_DEVICE` | Storage driver/mode change, disk failure |
| `CRITICAL_PROCESS_DIED` | Corrupt system files, failing disk |
| `WHEA_UNCORRECTABLE_ERROR` | Hardware: CPU, overclock, power |

Minidumps in `C:\Windows\Minidump` can be read with WinDbg (`!analyze -v`) or BlueScreenView to identify the driver.

## Performance and application problems

- **Slow PC:** Task Manager (CPU, memory, disk at 100%?), startup apps, free disk space (keep 15%+), malware scan, pending updates, SMART, HDD → SSD upgrade.
- **Application crashes:** Event Viewer → Application log (Event ID 1000), update or repair the app, clear its cache/profile, reinstall, check with another user profile (a corrupt **user profile** causes per-user problems).
- **Linux equivalents:** `journalctl -b -p err`, recovery mode in GRUB, `fsck`, reinstall packages.

## Common mistakes

- **Reinstalling Windows** before trying System Restore or uninstalling the last update.
- **Running chkdsk repeatedly on a failing drive** (back up first).
- **Ignoring the driver name** shown on the blue screen.
- **Disabling Windows Update permanently** after one bad update.

## Try it

1. After last night's update, a PC boots to a blue screen every time. What do you try, in order?
2. A user's Outlook crashes but works for other users on the same PC. Likely cause?

Possible answers: 1. Let WinRE start (or force it), try Startup Repair, then Uninstall Updates (latest quality update), then System Restore to before the update, then Safe Mode to remove a recently updated driver; collect the stop code; reinstall only as a last resort after backing up. 2. Something in that user's profile: a corrupt Outlook profile or cache, add-ins (start with `outlook.exe /safe`), or the user profile itself; recreate the Outlook profile.

## Summary

- WinRE offers Startup Repair, uninstalling updates, System Restore, Safe Mode and a command prompt.
- Use sfc, DISM, chkdsk and bcdboot to repair; Safe Mode and clean boot isolate drivers and software.
- Read stop codes and minidumps; troubleshoot slowness and crashes with Task Manager, Event Viewer and profile tests.

## Key terms

- **WinRE:** Windows Recovery Environment.
- **Safe Mode:** Booting with minimal drivers.
- **System Restore:** Rolling back system settings to an earlier point.
- **SFC / DISM:** Tools to repair Windows system files.
- **Stop code:** The error identifier on a blue screen.
