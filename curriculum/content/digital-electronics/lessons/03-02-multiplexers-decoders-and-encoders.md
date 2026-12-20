---
title: Multiplexers, decoders and encoders
module: 3
position: 2
minutes: 30
objectives:
  - Use multiplexers to select signals
  - Use decoders for addressing and seven-segment displays
  - Explain priority encoders
skills: [digital-logic-design]
sources:
  - title: "All About Circuits: Multiplexers and demultiplexers"
    url: https://www.allaboutcircuits.com/textbook/digital/chpt-9/multiplexers-demultiplexers/
  - title: "Wikipedia: Seven-segment display"
    url: https://en.wikipedia.org/wiki/Seven-segment_display
---

## Why this matters

Data in a computer is constantly routed: which register feeds the ALU, which memory chip answers an address, which digit a display shows. **Multiplexers** select, **decoders** activate exactly one output, and **encoders** compress. They're the plumbing of every processor and appear inside FPGA logic blocks.

## Multiplexer (MUX)

A 2ⁿ-to-1 multiplexer picks one of 2ⁿ data inputs using n **select** lines. A 2-to-1 MUX: Y = S'·D0 + S·D1. A 4-to-1 MUX uses two select bits.

A MUX can also implement **any** function: connect the truth-table outputs to the data inputs and the variables to the select lines. That's exactly how an FPGA **lookup table** works.

A **demultiplexer** does the reverse: sends one input to one of several outputs.

## Decoder

An n-to-2ⁿ decoder turns an n-bit code into **one-hot** outputs: exactly one output is active. A 3-to-8 decoder (74HC138) is used for **address decoding**: the top address bits choose which chip (RAM, ROM, I/O) is enabled.

A **seven-segment decoder** converts a 4-bit digit into the segments a–g of a display:

```python
SEGMENTS = {0: "abcdef", 1: "bc", 2: "abdeg", 3: "abcdg", 4: "bcfg",
            5: "acdfg", 6: "acdefg", 7: "abc", 8: "abcdefg", 9: "abcdfg"}

def draw(digits):
    rows = ["", "", ""]
    for d in digits:
        s = SEGMENTS[d]
        rows[0] += " " + ("_" if "a" in s else " ") + "  "
        rows[1] += ("|" if "f" in s else " ") + ("_" if "g" in s else " ") + ("|" if "b" in s else " ") + " "
        rows[2] += ("|" if "e" in s else " ") + ("_" if "d" in s else " ") + ("|" if "c" in s else " ") + " "
    print("\n".join(rows))

def mux4(d, s1, s0): return d[s1 * 2 + s0]          # 4-to-1 multiplexer
def decoder3to8(a2, a1, a0): return [int(i == a2 * 4 + a1 * 2 + a0) for i in range(8)]

draw([2, 0, 2, 6])
print("mux4([7, 3, 9, 1], select=10) ->", mux4([7, 3, 9, 1], 1, 0))
print("decoder 101 ->", decoder3to8(1, 0, 1))
print("segment 'e' is on for digits:", [d for d, s in SEGMENTS.items() if "e" in s])
```

```text
 _   _   _   _  
 _| | |  _| |_  
|_  |_| |_  |_| 
mux4([7, 3, 9, 1], select=10) -> 9
decoder 101 -> [0, 0, 0, 0, 0, 1, 0, 0]
segment 'e' is on for digits: [0, 2, 6, 8]
```

Each segment is a Boolean function of the 4 input bits; segment e is on for 0, 2, 6 and 8, so its K-map (with 10–15 as don't cares) simplifies a lot. Chips like the 74HC4511 do this; microcontrollers often do it in software with a lookup table.

## Encoder and priority encoder

An **encoder** does the opposite of a decoder: 2ⁿ inputs, one active, produce an n-bit code. If several inputs can be active, a **priority encoder** outputs the code of the highest-priority one, plus a "valid" flag. It's used for **interrupt controllers**: the most urgent interrupt wins.

## Common mistakes

- **Mixing up MUX and decoder**: a MUX selects data; a decoder activates one output.
- **Wrong select bit order** (S1 is the most significant).
- **Ignoring active-low outputs**: many decoder chips (74HC138) pull the selected output low.
- **Plain encoders with multiple active inputs**, giving garbage codes.

## Try it

How many select lines does a 16-to-1 MUX need, and what does a 2-to-4 decoder output for input 11?

Possible answer: 4 select lines (2⁴ = 16). For 11, only Y3 is active: Y3 Y2 Y1 Y0 = 1 0 0 0.

## Summary

- Multiplexers select one of many inputs and can implement any function, as FPGA LUTs do.
- Decoders produce one-hot outputs for addressing and displays.
- Priority encoders report the highest active input, as in interrupt controllers.

## Key terms

- **Multiplexer:** Selects one of several inputs by select lines.
- **Demultiplexer:** Routes one input to one of several outputs.
- **Decoder:** Converts an n-bit code into 2ⁿ one-hot outputs.
- **Priority encoder:** Outputs the index of the highest-priority active input.
- **One-hot:** Exactly one bit is 1.
- **Active low:** A signal that is asserted when 0.
