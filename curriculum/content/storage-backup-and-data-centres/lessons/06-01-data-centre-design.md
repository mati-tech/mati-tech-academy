---
title: Data centre design
module: 6
position: 1
minutes: 35
objectives:
  - Describe power, cooling and physical layout
  - Explain Uptime tiers and redundancy
  - Calculate PUE
skills: [data-centre-operations]
sources:
  - title: "Uptime Institute: Tier classification system"
    url: https://uptimeinstitute.com/tiers
  - title: "Wikipedia: Power usage effectiveness"
    url: https://en.wikipedia.org/wiki/Power_usage_effectiveness
  - title: "Wikipedia: Data center"
    url: https://en.wikipedia.org/wiki/Data_center
---

## Why this matters

Every cloud region, colocation facility and server room depends on the same physical foundations: reliable power, effective cooling, physical security and connectivity. Whether you run your own server room, choose a colocation provider or evaluate a cloud region, understanding these lets you judge resilience and cost, and avoid outages caused by something as mundane as a failed air conditioner.

## Power

```text
 utility feed A ─┐                         ┌─ PDU A ─┐
                 ├─ switchgear ─ UPS A ─────┤          ├─ server (dual power supplies)
 utility feed B ─┤   (+ generator, ATS)     └─ PDU B ─┘
                 └─ switchgear ─ UPS B ────── (second path)
```

- **Utility feeds** (ideally two, from different substations), **generators** (diesel, with fuel for 24–72 hours and refuelling contracts) and **automatic transfer switches** (ATS).
- **UPS** (uninterruptible power supply): batteries or flywheels bridge the seconds until generators start and condition power.
- **PDUs** (power distribution units) in racks; servers with **dual power supplies** on independent **A and B feeds**.
- Redundancy terms: **N** (just enough), **N+1** (one spare component), **2N** (two complete independent systems), **2N+1**.

## Cooling

Servers turn almost all electricity into heat. Cooling methods:

- **Hot aisle / cold aisle** layout: racks face each other so cold air enters fronts and hot air leaves backs; **containment** (enclosing the hot or cold aisle) prevents mixing.
- CRAC/CRAH units (computer room air conditioners/handlers), in-row coolers, rear-door heat exchangers.
- **Free cooling** using outside air or water when cold enough (efficient in northern climates, which is why many large data centres are in Finland, Sweden or Siberia).
- **Liquid cooling** (direct-to-chip, immersion) for dense AI/GPU racks of 40–100+ kW.
- ASHRAE recommends inlet temperatures of about 18–27 °C for most equipment.

## Efficiency: PUE

**Power usage effectiveness** = total facility power ÷ IT equipment power. 1.0 would mean every watt goes to IT; typical enterprise rooms are 1.6–2.0, modern hyperscale facilities about 1.1–1.2.

```python
it_kw = 400
facilities = {"old server room (CRAC, no containment)": 2.0, "colocation, containment": 1.5,
              "modern facility with free cooling": 1.2}
price_rub_per_kwh = 6.5
hours = 8760
print(f"IT load {it_kw} kW, electricity {price_rub_per_kwh} RUB/kWh")
for name, pue in facilities.items():
    total_kw = it_kw * pue
    cost = total_kw * hours * price_rub_per_kwh
    print(f"{name:40} PUE {pue}: {total_kw:6.0f} kW total, overhead {total_kw - it_kw:5.0f} kW, {cost / 1e6:6.1f} M RUB/year")
```

```text
IT load 400 kW, electricity 6.5 RUB/kWh
old server room (CRAC, no containment)   PUE 2.0:    800 kW total, overhead   400 kW,   45.6 M RUB/year
colocation, containment                  PUE 1.5:    600 kW total, overhead   200 kW,   34.2 M RUB/year
modern facility with free cooling        PUE 1.2:    480 kW total, overhead    80 kW,   27.3 M RUB/year
```

Improving PUE from 2.0 to 1.2 saves about 18 million roubles a year at this size, and a proportional amount of emissions. Other metrics: WUE (water usage), CUE (carbon usage).

## Tiers and redundancy

The **Uptime Institute Tier** classification describes infrastructure resilience:

| Tier | Description | Indicative availability |
|---|---|---|
| I | Basic capacity, single path, no redundancy | ~99.67% |
| II | Redundant components (N+1), single path | ~99.74% |
| III | **Concurrently maintainable**: any component can be maintained without shutting down IT; multiple paths, one active | ~99.98% |
| IV | **Fault tolerant**: any single failure doesn't affect IT; 2N paths active | ~99.99% |

(Availability figures are commonly quoted approximations; certification is about design and construction, and operational practices matter as much.) TIA-942 and EN 50600 are other standards; Russian facilities often certify against Uptime Tier III.

## Physical security and connectivity

- Perimeter, mantraps, badge and biometric access, CCTV, logged visits, locked racks or cages.
- Fire detection (VESDA early smoke detection) and suppression (gas such as FM-200/Novec or inert gases, pre-action sprinklers).
- **Carrier-neutral** facilities with several fibre providers entering by diverse routes; meet-me rooms for interconnection.
- Environmental monitoring: temperature, humidity, water leaks, power per rack.

## Common mistakes

- **Server rooms cooled by a single office air conditioner.**
- **Dual power supplies plugged into the same PDU.**
- **Untested generators and UPS batteries.**
- **Mixing hot and cold air** with gaps in racks (use blanking panels).
- **Single fibre path** into the building.

## Try it

You're evaluating two colocation providers for 10 racks. What questions would you ask about power and cooling?

Possible answer: Is the facility Tier III certified (design and constructed facility, not just "Tier III design")? Are there two utility feeds and how long can generators run without refuelling, with which refuelling contracts? Is UPS and cooling N+1 or 2N? Do racks get independent A and B feeds and what's the maximum kW per rack? What are the inlet temperature and humidity SLAs, containment type and PUE? How often are generators load-tested? What were past incidents and their causes? Which carriers are available, and do fibre routes enter the building separately?

## Summary

- Data centres depend on redundant power (feeds, generators, UPS, A/B paths) and cooling (aisle containment, free cooling, liquid cooling).
- PUE measures efficiency; lower PUE saves substantial money and emissions.
- Uptime Tiers describe resilience from basic (I) to fault tolerant (IV); physical security, fire protection and diverse connectivity complete the picture.

## Key terms

- **UPS:** Uninterruptible power supply.
- **ATS:** Automatic transfer switch between power sources.
- **N+1 / 2N:** One spare component / fully duplicated systems.
- **Hot/cold aisle containment:** Separating hot exhaust from cold intake air.
- **PUE:** Total facility power divided by IT power.
- **Concurrently maintainable:** Any component can be serviced without IT downtime (Tier III).
