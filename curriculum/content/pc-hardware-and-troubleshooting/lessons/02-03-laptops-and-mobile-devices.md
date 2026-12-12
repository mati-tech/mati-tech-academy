---
title: Laptops and mobile devices
module: 2
position: 3
minutes: 30
objectives:
  - Upgrade and replace common laptop parts safely
  - Diagnose battery, charging, keyboard and display problems
  - Support phones and tablets, including sync, email and security settings
skills: [pc-hardware-components, desktop-support]
sources:
  - title: "iFixit: Laptop repair guides"
    url: https://www.ifixit.com/Device/PC_Laptop
  - title: "Microsoft Support: Battery saving tips for Windows"
    url: https://support.microsoft.com/en-us/windows/battery-saving-tips-for-windows-a2e9c6a2-c0c2-4c19-97f4-5b0e5a5d2c47
  - title: "Android Help"
    url: https://support.google.com/android/
---

## Why this matters

Most staff now work on laptops and phones. They're dropped, overheated on beds, travel through airports and get coffee in the keyboard. Laptops are also harder to open than desktops, so knowing what can be fixed, how, and what to escalate saves time and money.

## Laptop parts you can usually service

| Part | Notes |
| --- | --- |
| **Storage** (M.2 NVMe/SATA, or 2.5" in older models) | Most common upgrade; clone or reinstall |
| **RAM** (SO-DIMM) | Only if not soldered; check maximum and slots |
| **Battery** | Internal on most modern laptops: screws and connectors, sometimes glued; use genuine or reputable parts |
| **Keyboard** | Often riveted to the top case in thin laptops (whole top-case replacement) |
| **Wi-Fi card** (M.2) | Sometimes soldered |
| **Fans and thermal paste** | Cleaning fixes many overheating laptops |
| **Screen / hinges / charging port** | Possible but delicate; check repair guides and part numbers |

Before opening: back up data, **disconnect the battery connector first** inside, use the right screwdrivers and plastic spudgers, photograph screw positions (they differ in length), check the manufacturer's service manual (Dell, HP, Lenovo publish them) or iFixit guides. Consider warranty: opening may void it, and business laptops often have on-site warranty service.

## Common laptop problems

| Symptom | Likely causes and checks |
| --- | --- |
| Battery drains fast | Battery wear (Windows: `powercfg /batteryreport`), background apps, brightness; replace if capacity is far below design |
| Doesn't charge | Adapter wattage and voltage, cable, charging port, battery health, firmware; try another known-good charger |
| Swollen battery (case lifting, trackpad raised) | **Stop using it**, don't charge or puncture it; replace and dispose of it safely |
| Overheating, loud fan | Dust, dried thermal paste, blocked vents (using on a bed), heavy background processes |
| Dim or flickering screen | Brightness settings, cable through hinge, backlight; test with an external monitor |
| Some keys don't work | Spills, keyboard layout, filter keys setting; external keyboard to confirm |
| Wi-Fi drops | Driver, power-saving setting on the adapter, router distance, antenna cables after repairs |

```text
powercfg /batteryreport /output "%USERPROFILE%\battery-report.html"
```

The report compares **design capacity** and **full charge capacity**; below about 60–70% the battery is worn.

## Phones and tablets

Support tasks for mobile devices:

- **Account and sync:** Google or Apple account, Microsoft 365 / Outlook mobile, contacts and calendar sync.
- **Email setup:** modern authentication (OAuth) with the provider's app or Exchange ActiveSync; older IMAP/SMTP settings (server names, ports 993/465/587, TLS).
- **Security:** screen lock with PIN/biometrics, OS updates, app updates only from official stores, encryption (on by default on modern devices), Find My Device / Find My.
- **Mobile device management (MDM):** organisations enrol phones in Intune, Google endpoint management or others to enforce passcodes, separate work data (Android work profile, managed apps), and wipe company data if lost.
- **Troubleshooting:** restart, check storage space, update apps and OS, clear app cache (Android), check battery health, reset network settings, and as a last resort back up and factory reset.

## Common mistakes

- **Prying a glued battery with metal tools**, risking fire.
- **Using a lower-wattage charger** and blaming the battery.
- **Losing tiny screws** or mixing lengths, which can puncture boards.
- **Factory-resetting a phone** before confirming the backup.

## Try it

1. A user's 3-year-old laptop lasts only 1 hour on battery. Describe your diagnosis steps.
2. A user lost their work phone in a taxi. What should IT do?

Possible answers: 1. Run `powercfg /batteryreport` to compare full charge capacity with design capacity (wear); check Task Manager and battery settings for apps using power; check brightness and power mode; update BIOS and drivers; if capacity is badly degraded, replace the battery. 2. Locate it with the MDM or Find My Device; if not recoverable, lock it and wipe company data (selective wipe) or the whole device per policy; revoke sessions and reset passwords for accounts used on it; note the incident; provide a replacement and restore from backup.

## Summary

- Laptops: storage, RAM (if socketed), batteries, fans and some ports are serviceable; follow service manuals, disconnect the battery, mind warranty.
- Diagnose battery, charging, heat, display, keyboard and Wi-Fi issues systematically; treat swollen batteries as hazards.
- Phones and tablets: accounts, email, security settings, MDM and a careful troubleshooting order.

## Key terms

- **Service manual:** Manufacturer instructions for disassembly and parts.
- **Battery report:** A Windows report of battery capacity and usage.
- **Swollen battery:** A dangerous, failing lithium-ion battery.
- **MDM:** Mobile device management.
- **Selective wipe:** Removing only company data from a device.
