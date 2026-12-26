---
title: Functional safety with ISO 26262
module: 4
position: 1
minutes: 45
objectives:
  - Perform hazard analysis and risk assessment
  - Determine ASILs
  - Derive safety requirements and mechanisms
skills: [automotive-safety-security]
sources:
  - title: "ISO 26262-1:2018: Road vehicles, functional safety, vocabulary"
    url: https://www.iso.org/standard/68383.html
  - title: "ISO 26262-3:2018: Concept phase (hazard analysis and risk assessment)"
    url: https://www.iso.org/standard/68385.html
  - title: "ISO 26262-5:2018: Product development at the hardware level"
    url: https://www.iso.org/standard/68387.html
---

## Why this matters

When electronics steer, brake and accelerate, a software bug or hardware fault can kill. **Functional safety** is about avoiding unreasonable risk from malfunctioning electrical and electronic systems. **ISO 26262** (second edition, 2018) is the standard for road vehicles: it defines a safety lifecycle from concept to decommissioning, a way to classify risk (**ASIL**, Automotive Safety Integrity Level, from A to D), and the processes, analyses and verification required at each level. Carmakers require suppliers to comply, and evidence of compliance is part of every safety-relevant development.

## The safety lifecycle in brief

1. **Item definition**: the function and its boundaries (for example "electric power steering").
2. **Hazard analysis and risk assessment (HARA)**: identify malfunctions (unintended steering torque, loss of assistance), the hazardous events they cause in operational situations, and classify each by **Severity** (S0–S3), **Exposure** (E0–E4) and **Controllability** (C0–C3).
3. **ASIL determination** from S, E and C: QM (normal quality management), A, B, C or D.
4. **Safety goals** for each hazard with its ASIL and safe state (for example "avoid unintended steering torque above X Nm, ASIL D").
5. **Functional and technical safety concepts**: safety mechanisms (monitoring, redundancy, plausibility checks, safe states) allocated to elements, with **fault tolerant time intervals**.
6. **Hardware and software development** with ASIL-dependent methods (for example MC/DC coverage and stricter reviews at ASIL D), **ASIL decomposition** into redundant independent parts.
7. **Verification, validation, safety case** and **confirmation measures** (reviews, audits, assessments).

## HARA and hardware metrics in code

The ASIL table in ISO 26262-3 can be expressed compactly: for S1–S3, E1–E4 and C1–C3, the sum S + E + C of 10 gives D, 9 gives C, 8 gives B, 7 gives A, and lower gives QM (any S0, E0 or C0 gives QM). The example runs a small HARA for an electric power steering system, then checks hardware architectural metrics against the ISO 26262-5 targets (single-point fault metric and latent fault metric):

```python
def asil(s, e, c):
    if 0 in (s, e, c): return "QM"
    return {10: "D", 9: "C", 8: "B", 7: "A"}.get(s + e + c, "QM")
hazards = [
    ("unintended steering torque", "motorway at high speed", 3, 4, 3),
    ("unintended steering torque", "parking manoeuvre", 1, 4, 2),
    ("sudden loss of assistance", "sharp curve at speed", 2, 4, 2),
    ("sudden loss of assistance", "parking manoeuvre", 1, 4, 1),
    ("steering locks", "driving on a country road", 3, 4, 3),
    ("assistance slightly too strong", "city driving", 1, 4, 1),
]
print(f"{'malfunction':32} {'situation':28} S E C  ASIL")
goals = {}
for m, sit, s, e, c in hazards:
    a = asil(s, e, c); print(f"{m:32} {sit:28} {s} {e} {c}  {a}")
    goals[m] = max(goals.get(m, "QM"), a, key="QMABCD".index)
print("\nsafety goals take the highest ASIL per malfunction:", goals)
targets = {"B": (0.90, 0.60), "C": (0.97, 0.80), "D": (0.99, 0.90)}
lam_total, lam_spf_residual, lam_latent = 1000.0, 6.0, 120.0          # failure rates in FIT for safety-related hardware
spfm = 1 - lam_spf_residual / lam_total
lfm = 1 - lam_latent / (lam_total - lam_spf_residual)
for a, (t_spfm, t_lfm) in targets.items():
    print(f"ASIL {a}: SPFM {spfm:.1%} (target >= {t_spfm:.0%}) {'ok' if spfm >= t_spfm else 'FAIL'}, "
          f"LFM {lfm:.1%} (target >= {t_lfm:.0%}) {'ok' if lfm >= t_lfm else 'FAIL'}")
```

```text
malfunction                      situation                    S E C  ASIL
unintended steering torque       motorway at high speed       3 4 3  D
unintended steering torque       parking manoeuvre            1 4 2  A
sudden loss of assistance        sharp curve at speed         2 4 2  B
sudden loss of assistance        parking manoeuvre            1 4 1  QM
steering locks                   driving on a country road    3 4 3  D
assistance slightly too strong   city driving                 1 4 1  QM

safety goals take the highest ASIL per malfunction: {'unintended steering torque': 'D', 'sudden loss of assistance': 'B', 'steering locks': 'D', 'assistance slightly too strong': 'QM'}
ASIL B: SPFM 99.4% (target >= 90%) ok, LFM 87.9% (target >= 60%) ok
ASIL C: SPFM 99.4% (target >= 97%) ok, LFM 87.9% (target >= 80%) ok
ASIL D: SPFM 99.4% (target >= 99%) ok, LFM 87.9% (target >= 90%) FAIL
```

Unintended steering torque at motorway speed and a locking steering wheel are ASIL D: severe, frequent situations that drivers can hardly control. The same malfunction while parking is only ASIL A, and the safety goal takes the highest level among all situations. The hardware design meets the ASIL D single-point fault target (diagnostics catch almost every fault that could directly violate the goal) but misses the latent-fault target: too many faults in safety mechanisms themselves could stay undetected. The fix is diagnostic coverage for the safety mechanisms (start-up tests, periodic self-tests), not better primary functionality.

## Software under ISO 26262

Part 6 covers software: requirements traceable to safety goals; architecture with **freedom from interference** between ASILs (memory protection, timing monitoring, protected communication with E2E protection); coding guidelines (MISRA); unit testing with ASIL-dependent coverage (MC/DC highly recommended at ASIL D); integration and verification against requirements. Tools used to produce or verify software need **tool qualification**.

## Common mistakes

- **HARA by habit**, copying ratings without real operational situations.
- **Lowering controllability** optimistically to reduce the ASIL.
- **Mixed ASIL software** without freedom from interference.
- **Ignoring latent faults** in safety mechanisms.
- **Safety as paperwork** at the end rather than design input.

## Try it

A brake-light controller fails so that brake lights don't turn on when braking. Rate the hazard on a motorway in dense traffic, determine the ASIL, and propose a safety mechanism.

Possible answer: severity S2 or S3 (a rear-end collision at speed difference, risk of injury); exposure E4 (braking in traffic is very common); controllability depends on following drivers noticing the deceleration, often rated C2. With S2, E4, C2 the sum is 8, so ASIL B (S3 would give C). Mechanisms: monitor lamp current to detect open circuits and command failures, redundant activation path (brake pedal switch directly to a lamp driver), warn the driver of a brake-light fault, and test the mechanism at each start.

## Summary

- ISO 26262 defines a safety lifecycle from item definition and HARA to verification and the safety case.
- ASILs follow from severity, exposure and controllability; safety goals take the highest ASIL across situations.
- Safety mechanisms, hardware metrics (SPFM, LFM), freedom from interference and ASIL-dependent methods implement the goals.

## Key terms

- **ASIL:** Automotive Safety Integrity Level (A–D, D highest).
- **HARA:** Hazard analysis and risk assessment.
- **Safety goal:** A top-level safety requirement derived from the HARA.
- **Freedom from interference:** Preventing lower-ASIL elements from causing failures in higher-ASIL ones.
- **Latent fault:** A fault that stays undetected, often in a safety mechanism.
