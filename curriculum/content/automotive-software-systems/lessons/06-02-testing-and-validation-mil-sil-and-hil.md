---
title: "Testing and validation: MIL, SIL and HIL"
module: 6
position: 2
minutes: 45
objectives:
  - Plan test levels
  - Run software-in-the-loop tests
  - Trace tests to requirements
skills: [automotive-software-development]
sources:
  - title: "ISO 26262-6:2018: Product development at the software level"
    url: https://www.iso.org/standard/68388.html
  - title: "Automotive SPICE (VDA QMC) process reference and assessment model"
    url: https://vda-qmc.de/en/automotive-spice/
  - title: "Chilenski and Miller: Applicability of modified condition/decision coverage to software testing (Software Engineering Journal, 1994)"
    url: https://doi.org/10.1049/sej.1994.0025
---

## Why this matters

Vehicle software is tested at many levels before it reaches customers: models in simulation, code on a PC, code on the real processor, ECUs connected to simulated vehicles, complete vehicles on test tracks. Each level catches different errors at different costs, and safety standards (ISO 26262) and process models (Automotive SPICE) require that every requirement is verified and every test is traceable. A well-designed test strategy finds problems early, when they're cheap to fix, and produces the evidence a safety case needs.

## Test levels

| Level | What runs | Against | Finds |
|---|---|---|---|
| **MIL** (model-in-the-loop) | Controller model | Plant model | Design and algorithm errors |
| **SIL** (software-in-the-loop) | Generated or hand-written code on a PC | Plant model, virtual ECU | Implementation errors, regression |
| **PIL** (processor-in-the-loop) | Code on the target processor | Simulated plant | Compiler, fixed-point, timing issues |
| **HIL** (hardware-in-the-loop) | Real ECU | Real-time simulator emulating sensors, actuators and networks | Integration, I/O, diagnostics, fault handling, timing |
| **Vehicle** | Complete vehicle | Test track, public roads | System behaviour, SOTIF, customer experience |

The **V-model** pairs each development step with its verification: requirements with system tests, architecture with integration tests, units with unit tests. Modern teams run SIL tests in CI on every change, HIL nightly, and keep virtual ECUs for early integration.

## Traceability and coverage

The example manages a small requirements-to-tests matrix, finds untested requirements and failing tests, and automatically finds an **MC/DC** test set for a brake-hold decision (`hold = pedal and (speed_low or not driver_present) and not fault`), checking that each condition is shown to independently affect the outcome:

```python
from itertools import product
requirements = {"BH-01": "hold applies when pedal pressed at low speed", "BH-02": "hold applies when driver absent",
                "BH-03": "hold never applies with a sensor fault", "BH-04": "hold releases within 300 ms on accelerator", "BH-05": "hold status shown on cluster"}
tests = {"T1": (["BH-01"], "SIL", "pass"), "T2": (["BH-02"], "SIL", "pass"), "T3": (["BH-03"], "HIL", "fail"),
         "T4": (["BH-01", "BH-04"], "HIL", "pass"), "T5": (["BH-04"], "vehicle", "pass")}
covered = {r for reqs, _, _ in tests.values() for r in reqs}
print("untested requirements:", sorted(set(requirements) - covered))
print("failing tests:", [(t, reqs, lvl) for t, (reqs, lvl, res) in tests.items() if res == "fail"])
conds = ["pedal", "speed_low", "driver_present", "fault"]
def hold(pedal, speed_low, driver_present, fault): return pedal and (speed_low or not driver_present) and not fault
rows = list(product([False, True], repeat=4))
pairs = {}
for c_i, c in enumerate(conds):                               # independence pairs: flip one condition, outcome flips
    for r in rows:
        r2 = list(r); r2[c_i] = not r2[c_i]; r2 = tuple(r2)
        if hold(*r) != hold(*r2): pairs.setdefault(c, []).append((r, r2))
chosen = set()
for c in conds:                                               # greedily reuse already chosen rows
    best = max(pairs[c], key=lambda p: (p[0] in chosen) + (p[1] in chosen)); chosen |= set(best)
fmt = lambda r: "".join("TF"[not v] for v in r)
print(f"exhaustive tests: {len(rows)}; MC/DC test set ({len(chosen)} tests, conditions pedal/speed_low/driver_present/fault):")
for r in sorted(chosen, key=fmt, reverse=True): print(f"   {fmt(r)} -> hold={hold(*r)}")
ok = all(any(p[0] in chosen and p[1] in chosen for p in pairs[c]) for c in conds)
print("each condition independently shown to affect the outcome:", ok)
```

```text
untested requirements: ['BH-05']
failing tests: [('T3', ['BH-03'], 'HIL')]
exhaustive tests: 16; MC/DC test set (5 tests, conditions pedal/speed_low/driver_present/fault):
   TTTF -> hold=True
   TFTF -> hold=False
   TFFT -> hold=False
   TFFF -> hold=True
   FFFF -> hold=False
each condition independently shown to affect the outcome: True
```

Traceability immediately shows a requirement with no test (the cluster display) and a failing HIL test for the fault requirement, which blocks release until fixed. For the brake-hold decision, exhaustive testing needs 16 combinations; MC/DC needs only a handful (for n conditions, at least n + 1 tests), yet demonstrates that every condition matters on its own, which is why ISO 26262 highly recommends it at ASIL D, and why it scales to decisions where exhaustive testing doesn't.

## HIL in practice

- Real-time simulators (dSPACE, NI, Vector, ETAS and open alternatives) run vehicle models and emulate sensors and loads at the ECU's pins.
- **Residual bus simulation** emulates all other ECUs' CAN and Ethernet traffic.
- **Fault injection**: open and short circuits, out-of-range signals, bus errors, corrupted messages, to test safety mechanisms and diagnostics.
- Test automation frameworks with requirement IDs in test metadata feed traceability reports.

## Common mistakes

- **Testing late**, mainly in vehicles.
- **Tests without requirement links**, or requirements without tests.
- **Only happy paths**, no fault injection or boundary values.
- **Flaky HIL tests** ignored instead of fixed.
- **Coverage as the goal** instead of requirement-based testing with coverage as a check.

## Try it

You have 300 requirements, a SIL environment and two HIL rigs. Sketch a test strategy.

Possible answer: write requirement-based tests with IDs for all 300; run unit tests and SIL scenario tests on every commit in CI (fast feedback, most functional coverage, MC/DC measured on safety-relevant units); run HIL nightly for I/O, diagnostics, timing, network integration and fault injection, prioritising safety requirements, with one rig for regression and one for new features; run targeted vehicle tests for system behaviour and SOTIF scenarios; publish a traceability report each night showing untested requirements, failures and coverage, and treat failures as release blockers.

## Summary

- MIL, SIL, PIL, HIL and vehicle tests find different errors at increasing cost; run cheap levels early and often.
- Every requirement needs traceable tests; reports show gaps and failures.
- MC/DC proves each condition's independent effect with few tests; HIL adds residual bus simulation and fault injection.

## Key terms

- **HIL:** Hardware-in-the-loop testing of a real ECU against a simulated environment.
- **SIL:** Software-in-the-loop testing of code on a PC.
- **Traceability:** Links between requirements, design, code and tests.
- **Residual bus simulation:** Emulating the network traffic of ECUs that aren't present.
- **V-model:** A development model pairing each design step with its verification.
