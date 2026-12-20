---
title: Timing, clocks and propagation delay
module: 5
position: 1
minutes: 30
objectives:
  - Calculate maximum clock frequency from delays
  - Explain setup and hold times
  - Describe metastability and synchronisers
skills: [sequential-circuit-design]
sources:
  - title: "Wikipedia: Static timing analysis"
    url: https://en.wikipedia.org/wiki/Static_timing_analysis
  - title: "Wikipedia: Metastability (electronics)"
    url: https://en.wikipedia.org/wiki/Metastability_(electronics)
---

## Why this matters

Gates aren't instant. Each takes nanoseconds or picoseconds to respond, and those delays decide how fast a chip can run. Timing problems cause the worst bugs in hardware: circuits that work in simulation and on most boards, then fail when warm or at a slightly higher clock.

## Propagation delay

**Propagation delay** (t_pd) is the time from an input change to the output settling. A 74HC00 NAND gate takes about 8–10 ns at 5 V; gates inside modern chips take tens of picoseconds. Delays add along a path, and the slowest path between two flip-flops is the **critical path**.

## Setup and hold

A flip-flop samples D correctly only if D is stable:

- for the **setup time** (t_su) **before** the clock edge, and
- for the **hold time** (t_h) **after** it.

The output then changes after the **clock-to-Q** delay (t_cq).

## Maximum clock frequency

For a path from one flip-flop, through logic, to the next:

**T_clk ≥ t_cq + t_logic + t_su** (plus clock skew), so f_max = 1 / T_clk.

```python
def f_max_mhz(t_cq, gate_delays, t_su, skew=0.0):
    period = t_cq + sum(gate_delays) + t_su + skew
    return period, 1000 / period                        # ns -> MHz

paths = {
    "74HC discrete, 3 gates": (14, [9, 9, 9], 5),
    "FPGA, 4 LUT levels": (0.5, [0.4, 0.4, 0.4, 0.4], 0.1),
    "FPGA, 4 LUTs + routing": (0.5, [0.4 + 0.6] * 4, 0.1),
}
for name, (cq, gates, su) in paths.items():
    period, f = f_max_mhz(cq, gates, su)
    print(f"{name:24} period {period:5.1f} ns -> f_max {f:6.0f} MHz")

clk_mhz = 100
_, f = f_max_mhz(0.5, [1.0] * 9, 0.1)
print(f"9 levels at {clk_mhz} MHz target: f_max {f:.0f} MHz, slack {1000 / clk_mhz - 1000 / f:+.1f} ns")
```

```text
74HC discrete, 3 gates   period  46.0 ns -> f_max     22 MHz
FPGA, 4 LUT levels       period   2.2 ns -> f_max    455 MHz
FPGA, 4 LUTs + routing   period   4.6 ns -> f_max    217 MHz
9 levels at 100 MHz target: f_max 104 MHz, slack +0.4 ns
```

**Slack** is the time to spare: positive slack means the path meets timing, negative means it fails. FPGA tools report slack for every path after place and route. To fix failing paths, **pipeline**: split long logic with extra registers, so each stage is shorter (more latency, higher clock).

Hold violations are different: they happen when a path is too **fast** (often due to clock skew), and slowing the clock doesn't fix them.

## Metastability and synchronisers

If D changes inside the setup–hold window, the flip-flop can become **metastable**: its output hovers between 0 and 1 for an unpredictable time before settling. This is unavoidable when a signal comes from **another clock domain** or from the outside world (a button, a sensor, a UART line).

The standard fix is a **two-flip-flop synchroniser**: pass the asynchronous signal through two flip-flops in series on the receiving clock. The first may go metastable, but it almost always settles before the second samples it. For multi-bit values crossing clock domains, use handshakes or asynchronous FIFOs, not separate synchronisers per bit.

## Clocks

A **crystal oscillator** gives a stable reference (8 MHz, 25 MHz); a **PLL** multiplies it to the core frequency (a 25 MHz crystal to 100 MHz). Clocks are routed through dedicated low-skew networks. Keep one clock per design region when you can, and never derive clocks from ordinary logic.

## Common mistakes

- **Ignoring routing delay**, which often exceeds logic delay in FPGAs.
- **Using asynchronous inputs directly** in state machines without synchronising.
- **Synchronising each bit of a bus separately.**
- **Fixing hold violations by slowing the clock** (it doesn't help).
- **Gated or logic-generated clocks.**

## Try it

A path has t_cq = 1 ns, logic of 12 ns and t_su = 2 ns. What's f_max? If you split the logic into two 6 ns stages with a register between, what's the new f_max?

Possible answer: 1 + 12 + 2 = 15 ns, so about 66.7 MHz. Pipelined: 1 + 6 + 2 = 9 ns, about 111 MHz, with one extra clock of latency.

## Summary

- Propagation delays add along paths; the critical path sets the clock period: T ≥ t_cq + t_logic + t_su.
- Slack shows whether timing is met; pipelining shortens paths.
- Asynchronous inputs cause metastability; use two-flip-flop synchronisers and proper clock-domain crossing.

## Key terms

- **Propagation delay:** Time from input change to output settling.
- **Critical path:** The slowest register-to-register path.
- **Setup / hold time:** Required stability before / after the clock edge.
- **Slack:** Spare time on a path; negative means a violation.
- **Metastability:** An unstable in-between output after a timing violation.
- **Pipelining:** Adding registers to split long paths.
