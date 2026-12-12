---
title: Upgrades, purchasing and lifecycle
module: 6
position: 2
minutes: 25
objectives:
  - Decide whether to upgrade, repair or replace a computer
  - Write a hardware specification and compare total cost of ownership
  - Manage assets through their lifecycle from purchase to disposal
skills: [pc-hardware-components, desktop-support]
sources:
  - title: "Microsoft: Windows 10 end of support"
    url: https://www.microsoft.com/en-us/windows/end-of-support
  - title: "Gartner glossary: Total cost of ownership"
    url: https://www.gartner.com/en/information-technology/glossary/total-cost-of-ownership-tco
  - title: "EPEAT: sustainable electronics registry"
    url: https://www.epeat.net/
---

## Why this matters

A cheap upgrade can add years to a PC; a bad purchase can cost more in lost time than the machine itself. Technicians are increasingly asked "should we upgrade or buy new?" and "what should we order?". Good answers combine hardware knowledge with simple cost thinking.

## Upgrade, repair or replace?

| Situation | Usually |
| --- | --- |
| Slow PC with an HDD | Upgrade to an SSD (biggest improvement per dollar) |
| 8 GB RAM, heavy multitasking | Add RAM (if not soldered) |
| Broken screen/keyboard on a 1-year-old laptop | Repair (warranty?) |
| CPU not supported by the current OS (for example Windows 11) and the old OS is out of support | Replace |
| Repair costs more than about half the value of a new equivalent | Replace |
| Many failures across a 5–6-year-old fleet | Planned replacement |

Business PCs typically refresh every **4–5 years** (laptops 3–4). Unsupported operating systems are a security risk: Windows 10 support ended in October 2025 (with paid Extended Security Updates available for a limited time).

## Writing a specification

Specify by need, not brand:

- **Office worker:** recent mid-range CPU (Core Ultra 5 / Ryzen 5), 16 GB RAM, 512 GB NVMe SSD, 14" Full HD screen, TPM 2.0, Wi-Fi 6E/7, 3-year next-business-day warranty.
- **Developer/analyst:** 32 GB RAM, 1 TB SSD, better CPU, external monitors.
- **Designer/engineer:** dedicated GPU, colour-accurate display, 32–64 GB RAM, workstation certifications.
- **Shared kiosk/reception:** small form factor, locked down, cheap.
- Also: standard models (easier support and spare parts), docking stations, business-class lines (better parts availability, manageability, longer warranty), **EPEAT/Energy Star** for energy and sustainability.

## Total cost of ownership (TCO)

TCO = purchase price + support + energy + downtime + disposal, over the device's life. A cheap consumer laptop can cost more over time:

```python
def tco(price, years, support_per_year, failures_per_year, hours_lost_per_failure, hourly_cost, watts, hours_per_year=2000, kwh_price=0.20):
    energy = watts / 1000 * hours_per_year * kwh_price * years
    downtime = failures_per_year * hours_lost_per_failure * hourly_cost * years
    return price + support_per_year * years + energy + downtime

consumer = tco(price=550, years=4, support_per_year=60, failures_per_year=1.0,
               hours_lost_per_failure=6, hourly_cost=25, watts=30)
business = tco(price=900, years=4, support_per_year=25, failures_per_year=0.3,
               hours_lost_per_failure=2, hourly_cost=25, watts=20)
print(f"Consumer laptop 4-year TCO: ${consumer:,.0f}")
print(f"Business laptop 4-year TCO: ${business:,.0f}")
```

```text
Consumer laptop 4-year TCO: $1,438
Business laptop 4-year TCO: $1,092
```

The numbers are assumptions; the point is to include support, downtime and energy, not just the price tag.

## Asset lifecycle

1. **Plan and procure:** standards, budget, approved vendors.
2. **Receive and record:** asset tag, serial number, user, location, warranty end date in an **asset management** system (often linked to the ITSM tool or Intune).
3. **Deploy:** imaging/Autopilot, enrol in management, hand over with a signed acceptable-use agreement.
4. **Maintain:** updates, repairs under warranty, moves between users (wipe and reissue).
5. **Retire:** sanitise (previous lesson), remove from management, recycle or resell, update records.

Track **software licences** alongside hardware, and keep a small stock of spares (keyboards, mice, chargers, docks, a few loan laptops).

## Common mistakes

- **Buying the cheapest consumer models** for a business fleet.
- **Many different models**, making support and spares hard.
- **Not recording warranty dates**, then paying for repairs that were free.
- **Keeping unsupported operating systems** to avoid buying new PCs.

## Try it

A 6-year-old office PC with an HDD, 8 GB RAM and a CPU unsupported by Windows 11 is slow. Upgrade or replace? Justify.

Possible answer: Replace. An SSD and RAM would make it faster, but its CPU can't run a supported Windows version, so it would remain a security risk; it's also at the end of a normal 4–5-year lifecycle. Buy a standard business model, migrate data, and sanitise and recycle the old PC (or reuse it with a supported Linux OS for non-sensitive purposes, if policy allows).

## Summary

- Upgrade (SSD, RAM) when cheap and effective; repair under warranty; replace when unsupported, uneconomic or at end of life.
- Specify by user need; standardise models; choose business lines with good warranties.
- Compare total cost of ownership and manage assets from purchase to disposal.

## Key terms

- **TCO:** Total cost of ownership over the device's life.
- **Refresh cycle:** How often devices are replaced.
- **Asset tag:** Identifier for tracking a device.
- **End of support:** When a vendor stops security updates.
- **EPEAT:** Registry for sustainable electronics.
