---
title: Printers and imaging devices
module: 3
position: 3
minutes: 25
objectives:
  - Compare laser, inkjet and thermal printers
  - Install network printers and manage the print queue
  - Troubleshoot common print and scan problems
skills: [desktop-support, hardware-troubleshooting]
sources:
  - title: "Microsoft Support: Fix printer connection and printing problems in Windows"
    url: https://support.microsoft.com/en-us/windows/fix-printer-connection-and-printing-problems-in-windows-fb830bff-7702-6349-33cd-9443fe987f73
  - title: "Microsoft Learn: Windows protected print mode"
    url: https://learn.microsoft.com/en-us/windows-hardware/drivers/print/windows-protected-print-mode
  - title: "CUPS: Common UNIX Printing System"
    url: https://www.cups.org/
---

## Why this matters

Printers generate a surprising share of help desk tickets: jammed paper, stuck queues, "it prints from my colleague's PC but not mine". Understanding how printing works and a few standard fixes clears most of them in minutes.

## Printer types

| Type | How it works | Good for | Maintenance |
| --- | --- | --- | --- |
| **Laser** | Laser draws on a drum; toner powder is transferred and melted by the **fuser** (hot!) | Offices, high volume, sharp text | Toner, drum, fuser kit, rollers |
| **Inkjet** | Nozzles spray liquid ink | Colour photos, low volume, homes | Ink cartridges/tanks, print-head cleaning |
| **Thermal** | Heat on special paper (direct) or a ribbon (transfer) | Receipts, shipping labels | Paper rolls, ribbons, clean the head |
| **Impact (dot matrix)** | Pins strike a ribbon | Multi-part carbon forms | Ribbons |

Multifunction printers (MFPs) add scanning, copying and fax; scanners use a flatbed or automatic document feeder (ADF) and can scan to email, a network folder (SMB) or the cloud.

## Connecting printers

- **USB:** simple, one computer.
- **Network (Ethernet/Wi-Fi):** give the printer a **reserved/static IP** so it doesn't change. Protocols: IPP (Internet Printing Protocol, port 631), raw port 9100, LPD; discovery by mDNS/Bonjour and WSD.
- **Print server:** Windows print server shares printers and deploys drivers by Group Policy; centralised queues and permissions; **Universal Print** in Microsoft 365 (cloud).
- **Driverless printing:** modern printers support IPP Everywhere/Mopria/AirPrint so no vendor driver is needed; Windows 11's **protected print mode** uses only the built-in Mopria-based driver.
- **Linux/macOS:** CUPS (`http://localhost:631`, `lpstat -p`).

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| Jobs stuck in queue | Cancel jobs; restart the **Print Spooler** service; clear `C:\Windows\System32\spool\PRINTERS` |
| Printer "offline" | Check power, network, IP address changed, ping it, correct port in printer properties |
| Paper jams | Follow the printer's jam path, remove paper gently (fuser hot), check paper type and rollers |
| Faded or streaky laser prints | Low toner, drum worn; repeating marks at regular intervals point to a roller/drum |
| Smudged toner that rubs off | Fuser failing |
| Missing colours or lines on inkjet | Clogged nozzles: run head cleaning, print a nozzle check |
| Garbled text | Wrong driver; reinstall the correct one |
| Scan to email fails | SMTP settings, authentication, mailbox permissions |

```text
net stop spooler
del /Q %systemroot%\System32\spool\PRINTERS\*
net start spooler
```

(Run as administrator. On Linux: `cancel -a` and `systemctl restart cups`.)

## Common mistakes

- **Leaving printers on DHCP** so the address changes and everyone's printer goes "offline".
- **Touching the fuser** right after use.
- **Installing a different driver on each PC** instead of a print server or driverless printing.
- **Leaving default admin passwords** on network printers, which are often exposed and unpatched.

## Try it

1. Everyone in an office suddenly can't print to the network printer, which shows "offline". The printer itself is on. What's the likely cause?
2. Laser prints show a faint mark repeating every 7.5 cm down the page. What does that suggest?

Possible answers: 1. Its IP address changed (DHCP lease) so PCs are sending to the old address: check the printer's current IP, set a DHCP reservation, update the port or use the hostname. 2. A defect on a rotating part whose circumference matches the spacing (drum, developer roller or fuser roller); compare with the printer's repeating-defect chart and replace that part.

## Summary

- Laser, inkjet, thermal and impact printers suit different uses and need different maintenance.
- Use reserved IPs, print servers or driverless printing for network printers.
- Restart the spooler for stuck queues; use symptoms (fading, smudging, repeating marks) to identify parts.

## Key terms

- **Fuser:** Hot rollers that melt toner onto paper.
- **Print Spooler:** Windows service that queues print jobs.
- **IPP:** Internet Printing Protocol.
- **Driverless printing:** Printing using standard protocols without a vendor driver.
- **ADF:** Automatic document feeder.
