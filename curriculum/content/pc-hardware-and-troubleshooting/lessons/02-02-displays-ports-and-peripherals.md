---
title: Displays, ports and peripherals
module: 2
position: 2
minutes: 25
objectives:
  - Identify common ports and cables and what they carry
  - Choose display connections and configure multiple monitors
  - Install and troubleshoot common peripherals
skills: [pc-hardware-components, desktop-support]
sources:
  - title: "USB Implementers Forum: USB4 and USB-C"
    url: https://www.usb.org/usb4
  - title: "Microsoft Support: How to use multiple monitors in Windows"
    url: https://support.microsoft.com/en-us/windows/how-to-use-multiple-monitors-in-windows-329c6962-5a4d-b481-7baa-bec9671f728a
  - title: "VESA DisplayPort"
    url: https://vesa.org/displayport-developer/about-displayport/
---

## Why this matters

"My second monitor doesn't work", "the USB drive isn't recognised", "the dock stopped charging my laptop": these are daily help desk tickets. Knowing what each connector can do (and can't) solves most of them quickly.

## Ports and cables

| Connector | Carries | Notes |
| --- | --- | --- |
| **USB-A** | Data, power | USB 2.0 (480 Mbit/s), USB 3.x (5–20 Gbit/s; often blue) |
| **USB-C** | Depends on the device: data, video (DisplayPort Alt Mode), power (USB Power Delivery up to 100–240 W), Thunderbolt/USB4 | Same shape, very different capabilities; check the icons and specifications; cables differ too |
| **Thunderbolt 3/4/5, USB4** | 40–80+ Gbit/s data, video, power, PCIe | Docks with many monitors and devices through one cable |
| **HDMI** | Video and audio | Common on TVs and monitors; HDMI 2.1 for 4K at high refresh rates |
| **DisplayPort** | Video and audio | Common on PCs and monitors; supports daisy-chaining (MST) |
| **DVI, VGA** | Video (VGA analogue) | Legacy; adapters may be needed for old projectors |
| **RJ45 (Ethernet)** | Network | 1 Gbit/s common; 2.5 Gbit/s on newer boards |
| **3.5 mm audio** | Analogue audio | Headsets: combined or separate mic/headphone jacks |

Wireless: **Bluetooth** (keyboards, mice, headsets), **Wi-Fi**, **NFC** (phones, payments).

## Displays

- **Resolution** (1920×1080 Full HD, 2560×1440, 3840×2160 4K), **refresh rate** (60 Hz office, 144 Hz+ gaming), **panel type** (IPS for colour and angles, VA for contrast, OLED), **size** and **scaling** (Windows Display settings, 125–150% on high-resolution laptops).
- **Multiple monitors:** Settings → System → Display → identify, arrange, extend or duplicate (Windows key + P for quick switching). Check the outputs and the GPU's maximum number of displays; docks on USB-C need DisplayPort Alt Mode or DisplayLink drivers.
- **Projectors:** duplicate mode, correct input source, resolution matching the projector's native resolution.

## Peripherals

- **Plug and play:** most USB devices use built-in drivers. Specialised devices (scanners, signature pads, label printers, card readers) need vendor drivers.
- **Device Manager** (`devmgmt.msc`) shows devices with problems (yellow triangle), lets you update, roll back or uninstall drivers. On Linux, `lsusb`, `dmesg -w` while plugging in.
- **Power:** high-power devices may need a powered USB hub; front-panel ports sometimes supply less.
- **Bluetooth pairing:** discoverable mode, remove old pairings when problems occur, check battery.

## Quick fixes for common tickets

| Problem | Check |
| --- | --- |
| Second monitor "no signal" | Correct input on the monitor, cable seated, output port on the right GPU, Windows + P "Extend", driver |
| Laptop doesn't charge from a USB-C dock | Dock wattage vs laptop requirement, the right port (some laptops charge only on one), cable rated for the power |
| USB device not recognised | Another port/cable, Device Manager errors, power (hub), test on another PC, driver |
| Blurry text on a monitor | Not running at native resolution, or scaling settings |
| Keyboard types wrong characters | Keyboard layout / input language settings |

## Common mistakes

- **Assuming every USB-C port supports video or charging.**
- **Using cheap USB-C cables** that can't carry the required power or data rate.
- **Low resolution or wrong refresh rate** left at defaults.
- **Installing drivers from random websites.**

## Try it

1. A user's new monitor connected by HDMI runs at only 30 Hz at 4K. Why might that be?
2. Which cable and port would you use to connect a laptop to a dock that should charge it and drive two monitors?

Possible answers: 1. The port or cable only supports HDMI 1.4 (4K at 30 Hz): use an HDMI 2.0/2.1 cable and port, or DisplayPort; also check the GPU output and the chosen refresh rate in display settings. 2. A Thunderbolt 4/USB4 (or USB-C with DisplayPort Alt Mode and Power Delivery) port and a certified cable of sufficient wattage, with a dock supporting two displays (MST or Thunderbolt), checking the laptop supports multiple displays through that port.

## Summary

- Know what each connector carries; USB-C capabilities vary by device and cable.
- Configure resolution, refresh rate, scaling and multiple displays; docks need the right port and power.
- Use Device Manager and logs to troubleshoot peripherals; use vendor drivers from official sources.

## Key terms

- **USB Power Delivery:** Charging standard over USB-C.
- **DisplayPort Alt Mode:** Video over a USB-C connector.
- **Thunderbolt / USB4:** High-speed connections carrying data, video and power.
- **Refresh rate:** How many times per second the display updates.
- **Device Manager:** The Windows tool for viewing and managing hardware drivers.
