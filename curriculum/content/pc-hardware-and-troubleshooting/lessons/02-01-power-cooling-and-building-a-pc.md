---
title: Power, cooling and building a PC
module: 2
position: 1
minutes: 40
objectives:
  - Size and choose a power supply and protect against power problems
  - Plan cooling and airflow
  - Assemble a PC safely, step by step, and verify the first boot
skills: [pc-hardware-components]
sources:
  - title: "Intel: How to build a PC"
    url: https://www.intel.com/content/www/us/en/gaming/resources/how-to-build-a-gaming-pc.html
  - title: "80 PLUS certification (CLEAResult)"
    url: https://www.clearesult.com/80plus/
  - title: "iFixit: Electrostatic discharge"
    url: https://www.ifixit.com/Wiki/Preventing_Electrostatic_Discharge
---

## Why this matters

A cheap, poor power supply can kill every component it powers, and bad cooling makes a fast computer slow and unstable. Building or rebuilding a PC is a core technician skill, and doing it carefully avoids damaged parts and hours of troubleshooting.

## Power supplies

- **Wattage:** add up the main consumers (CPU and GPU power, plus about 50–100 W for the rest) and add headroom (30–50%). Office PCs with integrated graphics need 300–450 W; gaming PCs with a mid-range graphics card 650–850 W. Manufacturers' PSU calculators help.

```python
parts = {"CPU (e.g. 65 W TDP, peaks higher)": 90, "Graphics card (board power)": 220,
         "Motherboard + RAM": 50, "2 SSDs + fans + USB devices": 40}
load = sum(parts.values())
for name, watts in parts.items():
    print(f"{name:36s} {watts:4d} W")
print(f"{'estimated peak load':36s} {load:4d} W")
print(f"recommended PSU (load + 40% headroom): about {round(load * 1.4, -1):.0f} W → choose a quality 550–650 W unit")
```

```text
CPU (e.g. 65 W TDP, peaks higher)      90 W
Graphics card (board power)           220 W
Motherboard + RAM                      50 W
2 SSDs + fans + USB devices            40 W
estimated peak load                   400 W
recommended PSU (load + 40% headroom): about 560 W → choose a quality 550–650 W unit
```

- **Efficiency:** 80 PLUS ratings (Bronze, Gold, Platinum…) waste less energy as heat.
- **Quality matters more than watts:** reputable brands, protections (OVP, OCP, SCP, OTP), enough correct connectors (24-pin ATX, 8-pin EPS CPU, PCIe 8-pin or 12V-2x6 for graphics cards).
- **Form factor:** ATX for most cases, SFX for small builds; laptops use external adapters (check voltage and wattage when replacing).
- **Power problems:** in regions with unstable mains, use a **surge protector** and, for important machines, a **UPS** (uninterruptible power supply) to ride through outages and shut down cleanly; an AVR (automatic voltage regulation) UPS helps with voltage drops.

## Cooling and airflow

- **CPU cooler:** the stock cooler is fine for low-power CPUs; tower air coolers or AIO liquid coolers for powerful ones. Thermal paste between CPU and cooler (a pea-sized amount; many coolers come pre-applied).
- **Airflow:** intake at the front/bottom, exhaust at the rear/top; slightly more intake than exhaust (positive pressure) reduces dust.
- **Dust:** filters and regular cleaning (compressed air, holding fans still) are essential in dusty environments.
- **Monitoring:** HWiNFO or `sensors` (Linux): CPU under load typically 60–85 °C; sustained 95 °C+ means throttling and a cooling problem.

## Safety first

- **Unplug** the computer and press the power button to drain residual power.
- **Never open a power supply** or CRT monitor: they hold dangerous charges.
- **ESD (electrostatic discharge)** can damage parts invisibly: use an anti-static wrist strap connected to the case, work on a non-carpeted surface, hold parts by the edges, keep them in anti-static bags until installed.
- Mind sharp case edges; lift heavy items properly; keep liquids away.

## Building: step by step

1. **Prepare:** check compatibility (PCPartPicker), read the motherboard manual, update firmware later if needed.
2. **On the desk, outside the case:** install the CPU (align the triangle marker; no force on the pins), RAM in the recommended slots, M.2 SSD, and the CPU cooler.
3. **Optional bench test:** connect PSU, one RAM, CPU cooler and display; short the power pins or press the board's button; check you reach the firmware screen.
4. **Case:** install I/O shield (if separate), standoffs matching the board, then the motherboard.
5. **Power:** PSU in, then cables: 24-pin, CPU 8-pin (EPS), graphics card power, SATA power to drives.
6. **Front panel:** power switch, reset, LEDs (follow the manual's diagram), front USB and audio headers.
7. **Expansion:** graphics card in the top PCIe x16 slot, secured with screws; drives; fans connected to headers.
8. **Cable management:** route behind the motherboard tray; nothing touching fans.
9. **First boot:** enter UEFI; check CPU, RAM amount and speed, drives detected, temperatures; enable XMP/EXPO.
10. **Install the OS** (module 3), drivers and updates; run a short stress test (for example OCCT or Prime95 for 15–30 minutes) and a memory test.

## Common mistakes

- **Forgetting the CPU 8-pin power** (the PC won't start) or the graphics card power.
- **Monitor plugged into the motherboard** when a graphics card is installed.
- **Bent CPU socket pins** from forcing the CPU.
- **No thermal paste** or a cooler without its protective film removed.

## Try it

1. A new build powers on (fans spin) but there's no image and the motherboard's DRAM LED is lit. What do you check?
2. Estimate a PSU for an office PC with a 65 W CPU, integrated graphics, one SSD and two fans.

Possible answers: 1. The memory: reseat the modules firmly in the recommended slots (A2/B2), try one module at a time, check it's the correct type and on the board's support list (QVL), and clear CMOS if settings were changed; memory training on first boot can also take a minute or two. 2. Peak around 90 W (CPU) + 40 W (board, RAM) + 15 W (SSD, fans, USB) ≈ 150 W; a quality 300–400 W 80 PLUS unit is plenty.

## Summary

- Size PSUs from component power plus headroom; buy quality with protections and correct connectors; use surge protection and a UPS where power is unreliable.
- Plan airflow, apply thermal paste correctly, keep systems clean and monitor temperatures.
- Work safely (unplugged, ESD protection) and build step by step, verifying in firmware and with stress and memory tests.

## Key terms

- **PSU:** Power supply unit.
- **80 PLUS:** An efficiency certification for power supplies.
- **UPS:** Uninterruptible power supply with a battery.
- **Thermal paste:** Material improving heat transfer between CPU and cooler.
- **ESD:** Electrostatic discharge, which can damage components.
- **Thermal throttling:** Slowing down to avoid overheating.
