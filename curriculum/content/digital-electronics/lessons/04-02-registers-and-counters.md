---
title: Registers and counters
module: 4
position: 2
minutes: 30
objectives:
  - Build shift registers and parallel registers
  - Design binary and modulo counters
  - Divide clock frequencies
skills: [sequential-circuit-design]
sources:
  - title: "All About Circuits: Shift registers"
    url: https://www.allaboutcircuits.com/textbook/digital/chpt-12/introduction-to-shift-registers/
  - title: "All About Circuits: Counters"
    url: https://www.allaboutcircuits.com/textbook/digital/chpt-11/binary-count-sequence/
---

## Why this matters

Group flip-flops and you get **registers**, which hold the values a CPU works on, and **counters**, which drive timers, PWM outputs, clock dividers and memory addresses. A microcontroller's timer peripheral is essentially a configurable counter.

## Registers

An **n-bit register** is n D flip-flops sharing a clock. A **load enable** input chooses between loading new data and keeping the old value: a 2-to-1 MUX in front of each flip-flop selects D or Q.

A **shift register** connects each flip-flop's output to the next one's input, so bits move one place per clock:

- **Serial in, parallel out (SIPO)**: send bits one at a time, read them all at once. The **74HC595** uses this to drive 8 LEDs from 3 microcontroller pins.
- **Parallel in, serial out (PISO)**: load many inputs at once, shift them out (74HC165, for reading many buttons).
- Shift registers are the heart of serial links such as **SPI** and **UART**.

## Counters

A **binary counter** adds 1 on every clock edge. A **modulo-N counter** resets to 0 after N − 1: a mod-10 counter counts 0–9 for a digit of a clock display.

```python
class Counter:
    def __init__(self, bits, modulo=None):
        self.bits, self.mod, self.q = bits, modulo or 2**bits, 0
    def clock(self, enable=1, reset=0):          # behaviour at one rising edge
        if reset: self.q = 0
        elif enable: self.q = (self.q + 1) % self.mod
        return self.q

c4, c10 = Counter(4), Counter(4, modulo=10)
print("4-bit:", [c4.clock() for _ in range(18)])
print("mod-10:", [c10.clock() for _ in range(12)])

class ShiftRegister:
    def __init__(self, n): self.bits = [0] * n
    def clock(self, serial_in):
        self.bits = [serial_in] + self.bits[:-1]
        return "".join(map(str, self.bits))
sr = ShiftRegister(8)
for bit in [1, 0, 1, 1, 0, 0, 1, 0]:
    state = sr.clock(bit)
print("after shifting in 10110010:", state, "(first bit is now at the far end)")

f_clk = 16_000_000                                # a 16 MHz microcontroller clock
for prescaler in [8, 64, 1024]:
    tick = f_clk / prescaler
    print(f"prescaler {prescaler:4}: counter ticks at {tick:>9,.0f} Hz; 16-bit overflow every {65536 / tick * 1000:.1f} ms")
```

```text
4-bit: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0, 1, 2]
mod-10: [1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 1, 2]
after shifting in 10110010: 01001101 (first bit is now at the far end)
prescaler    8: counter ticks at 2,000,000 Hz; 16-bit overflow every 32.8 ms
prescaler   64: counter ticks at   250,000 Hz; 16-bit overflow every 262.1 ms
prescaler 1024: counter ticks at    15,625 Hz; 16-bit overflow every 4194.3 ms
```

Each bit of a binary counter toggles at half the rate of the bit below it, so bit n is the clock divided by 2ⁿ⁺¹. Microcontroller timers combine a **prescaler** (divider) with a counter and a **compare** register to generate periodic interrupts and PWM.

## Synchronous and ripple counters

- A **ripple counter** clocks each flip-flop from the previous one's output. It's simple, but bits change at slightly different times, so outputs glitch through wrong values.
- A **synchronous counter** clocks every flip-flop from the same clock and uses logic to decide which bits toggle. All bits change together. Use synchronous counters in real designs.

## Common mistakes

- **Ripple counters driving logic** that decodes their outputs, producing glitches.
- **Off-by-one modulo**: a mod-10 counter resets after 9, not 10.
- **Forgetting the latch (storage register) pin** on a 74HC595, so outputs never update.
- **Timer overflow miscalculations** from forgetting the prescaler.

## Try it

A 50 MHz FPGA clock needs to blink an LED at 1 Hz (on 0.5 s, off 0.5 s). How large must the counter count, and how many bits does it need?

Possible answer: toggle the LED every 0.5 s = 25 000 000 clock cycles, so count 0 to 24 999 999. That needs 25 bits (2²⁴ = 16.8 million is too small; 2²⁵ = 33.5 million is enough).

## Summary

- Registers are flip-flops sharing a clock with a load enable; shift registers move bits for serial links and I/O expansion.
- Counters add 1 each clock; modulo counters wrap at N; each bit divides the clock by two.
- Prefer synchronous counters; timers are prescaler plus counter plus compare.

## Key terms

- **Register:** A group of flip-flops storing a multi-bit value.
- **Shift register:** Flip-flops chained so bits move one place per clock.
- **Modulo-N counter:** A counter that wraps to 0 after N states.
- **Prescaler:** A divider that slows the clock reaching a counter.
- **Ripple counter:** A counter whose flip-flops clock each other.
