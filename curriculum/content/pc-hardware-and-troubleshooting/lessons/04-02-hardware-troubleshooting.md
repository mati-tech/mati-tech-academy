---
title: Hardware troubleshooting
module: 4
position: 2
minutes: 30
objectives:
  - Diagnose no-power, no-POST and no-display problems
  - Test memory, storage, power and thermal faults
  - Read SMART data and hardware diagnostic results
skills: [hardware-troubleshooting, pc-hardware-components]
sources:
  - title: "MemTest86"
    url: https://www.memtest86.com/
  - title: "smartmontools"
    url: https://www.smartmontools.org/
  - title: "Microsoft Learn: Windows Memory Diagnostic"
    url: https://learn.microsoft.com/en-us/troubleshoot/windows-client/performance/use-windows-memory-diagnostic
---

## Why this matters

Hardware faults are often intermittent and confusing: random crashes may be RAM, power or heat. A structured approach based on symptoms leads you to the faulty part instead of replacing things at random.

## Symptom → likely cause

| Symptom | Likely causes | Tests |
| --- | --- | --- |
| **Nothing at all** (no fans, no lights) | Power outlet, PSU switch, cable, PSU, front-panel power switch header | Try another outlet/cable; PSU tester or paperclip test (only if trained); short power-switch pins with a screwdriver |
| **Fans spin, no display, no beep** | RAM, CPU power cable, GPU, monitor input, motherboard | Debug LEDs, reseat RAM/GPU, one RAM stick, minimum boot, try integrated graphics |
| **Beeps or LED codes** | Specific component reported by firmware | Look up the code in the motherboard/PC manual |
| **Random restarts or freezes** | Overheating, PSU, RAM, drivers | Temperatures (HWiNFO), memory test, Event Viewer (Kernel-Power 41), stress test |
| **Blue screens (BSOD)** | Drivers, RAM, storage | Note the stop code; memory test; SMART; recently changed drivers |
| **Clicking/grinding noise** | Failing HDD | Back up immediately, SMART |
| **Burning smell, swollen capacitors** | PSU or board failure | Power off immediately; replace |
| **Slow, then disk errors** | Failing drive | SMART, `chkdsk`, vendor tool |
| **Loud fans, throttling** | Dust, dried thermal paste, failed fan | Clean, repaste, check fan speeds in firmware |

## Testing memory

- **Windows Memory Diagnostic** (`mdsched.exe`) or **MemTest86** (bootable USB, more thorough; run several passes).
- Any error = bad RAM (or unstable XMP settings). Test sticks one at a time to find which.

## Testing storage with SMART

SMART (Self-Monitoring, Analysis and Reporting Technology) attributes predict drive failure. Key values: **reallocated sectors**, **pending sectors**, **uncorrectable errors** (HDD/SATA SSD); **percentage used**, **media errors**, **available spare** (NVMe).

```text
sudo smartctl -a /dev/nvme0
```

The Python below interprets a few SMART values the way a technician would:

```python
drives = {
    "Office PC HDD": {"reallocated": 0, "pending": 0, "power_on_hours": 21000},
    "Reception HDD": {"reallocated": 184, "pending": 12, "power_on_hours": 38000},
    "Laptop NVMe": {"percentage_used": 97, "media_errors": 0},
}
for name, d in drives.items():
    issues = []
    if d.get("reallocated", 0) > 0 or d.get("pending", 0) > 0:
        issues.append("bad sectors: back up and replace")
    if d.get("percentage_used", 0) >= 90:
        issues.append("SSD near end of rated life: plan replacement")
    if d.get("media_errors", 0) > 0:
        issues.append("media errors: replace")
    print(f"{name}: {'; '.join(issues) or 'healthy'}")
```

```text
Office PC HDD: healthy
Reception HDD: bad sectors: back up and replace
Laptop NVMe: SSD near end of rated life: plan replacement
```

Windows: `wmic diskdrive get status` gives only a basic OK/Pred Fail; use CrystalDiskInfo or the manufacturer's tool for details.

## Power and heat

- **Multimeter:** check PSU rails (12 V, 5 V, 3.3 V should be within about ±5%) and wall outlets (only if trained in electrical safety).
- **Temperatures:** CPUs throttle around 95–100 °C; sustained idle temperatures above about 60 °C suggest cooling problems.
- **Kernel-Power Event ID 41** in Event Viewer means the PC lost power without shutting down cleanly: PSU, overheating, or someone held the power button.

## Common mistakes

- **Replacing the motherboard first** when RAM or the PSU was the culprit.
- **Ignoring SMART warnings** until the drive dies.
- **Running stress tests on a failing drive** (back up first; diagnostics add load).
- **Testing PSU voltages live** without training.

## Try it

1. A PC restarts randomly when playing games but is fine for office work. List your theories and tests.
2. A Reception HDD shows 184 reallocated sectors and 12 pending sectors. What do you tell the user and what do you do?

Possible answers: 1. Overheating (monitor CPU/GPU temperatures under load, clean dust), PSU unable to supply GPU load (check wattage, test with a known-good PSU), unstable GPU driver or overclock (clean driver install, stock clocks), RAM (memtest); check Event Viewer for Kernel-Power 41 and WHEA errors. 2. The drive is failing; back up their data now, then replace it (ideally with an SSD) and restore or clone, before it fails completely.

## Summary

- Map symptoms to causes: no power, no POST, codes, crashes, noises, heat.
- Test RAM with memory diagnostics, drives with SMART, power with testers, heat with monitoring tools.
- Back up first, swap known-good parts, and replace failing parts before they fail completely.

## Key terms

- **SMART:** Drive self-monitoring data that predicts failure.
- **Reallocated sector:** A bad area the drive has replaced with spare space.
- **MemTest86:** A bootable memory testing tool.
- **Kernel-Power 41:** Windows event for unexpected power loss.
- **Thermal throttling:** Slowing down to avoid overheating.
