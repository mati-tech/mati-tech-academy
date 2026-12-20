---
title: Programmable logic and FPGAs
module: 6
position: 1
minutes: 30
objectives:
  - Explain PLDs, CPLDs and FPGAs
  - Describe LUTs, flip-flops and routing
  - Outline the FPGA design flow
skills: [hardware-interfacing-hdl]
sources:
  - title: "Wikipedia: Field-programmable gate array"
    url: https://en.wikipedia.org/wiki/Field-programmable_gate_array
  - title: "YosysHQ: Yosys open synthesis suite"
    url: https://yosyshq.net/yosys/
  - title: "nextpnr: portable FPGA place and route"
    url: https://github.com/YosysHQ/nextpnr
---

## Why this matters

Wiring 74HC chips doesn't scale beyond small projects, and designing a custom chip (ASIC) costs millions. **FPGAs** (field-programmable gate arrays) fill the gap: chips with thousands to millions of logic cells that you configure with a design file. They're used for prototyping chips, high-speed signal processing, networking, video, trading systems and space hardware, and the skills transfer directly to chip design.

## From PLDs to FPGAs

- **PLDs/PALs** (1970s–80s): programmable AND–OR arrays implementing sum-of-products logic.
- **CPLDs**: several PLD blocks with an interconnect; non-volatile, instant-on, small (hundreds of flip-flops).
- **FPGAs**: a large grid of configurable logic blocks, memory and special blocks connected by programmable routing.

## Inside an FPGA

| Element | What it does |
|---|---|
| **LUT** (lookup table) | A small memory (typically 4–6 inputs) holding a truth table: implements any function of its inputs. It's a multiplexer selecting stored bits (lesson 3.2) |
| **Flip-flops** | Registers next to each LUT for sequential logic |
| **Carry chains** | Fast dedicated paths for adders and counters |
| **Block RAM** | Kilobits of SRAM for buffers and FIFOs |
| **DSP blocks** | Hardware multipliers and accumulators |
| **Routing** | Programmable switches connecting everything |
| **I/O blocks** | Configurable pins supporting standards like LVCMOS 3.3 V or LVDS |
| **PLLs** | Clock generation |

Most FPGAs store their configuration in SRAM, so they load a **bitstream** from external flash at power-up.

## The design flow

1. **Describe** the design in an HDL (Verilog, SystemVerilog or VHDL).
2. **Simulate** with a testbench (Icarus Verilog, Verilator, ModelSim/Questa).
3. **Synthesise**: convert HDL to LUTs, flip-flops and blocks (Yosys, Vivado, Quartus).
4. **Place and route**: assign elements to locations and connect them (nextpnr, Vivado).
5. **Timing analysis**: check every path has positive slack (lesson 5.1).
6. **Generate the bitstream** and program the board.
7. **Debug on hardware** with an internal logic analyser (ILA, SignalTap) or LEDs and a scope.

Open-source tools (Yosys + nextpnr) support low-cost boards such as Lattice iCE40 and ECP5; vendor tools (AMD Vivado, Intel Quartus, Gowin) support their own families.

## FPGA, microcontroller or ASIC?

| Choose | When |
|---|---|
| Microcontroller | Sequential control, low cost and power, software flexibility |
| FPGA | Massive parallelism, precise timing, custom interfaces, reconfiguration |
| ASIC | Very high volumes, lowest power and cost per unit, after the design is stable |

Many products combine them: SoC FPGAs (AMD Zynq, Intel Cyclone V SoC) put ARM cores next to the FPGA fabric.

## Common mistakes

- **Writing HDL like software**: it describes hardware that all runs in parallel.
- **Skipping simulation** and debugging only on the board.
- **Ignoring timing reports** and warnings about inferred latches.
- **Not constraining pins and clocks** in the constraints file.

## Try it

How many configuration bits does a 6-input LUT hold, and what does that tell you about the functions it can implement?

Possible answer: 2⁶ = 64 bits, one per input combination. Any Boolean function of 6 inputs fits, since the LUT just stores its truth table.

## Summary

- FPGAs are grids of LUTs, flip-flops, memory and DSP blocks connected by programmable routing.
- The flow is HDL, simulation, synthesis, place and route, timing analysis and bitstream.
- Choose microcontrollers for control, FPGAs for parallel or timing-critical hardware, ASICs for high volume.

## Key terms

- **FPGA:** A chip whose logic and wiring are configured after manufacture.
- **LUT:** A small memory implementing any function of its inputs.
- **Bitstream:** The configuration file loaded into an FPGA.
- **Synthesis:** Translating HDL into hardware elements.
- **Place and route:** Mapping elements to physical locations and connecting them.
- **HDL:** Hardware description language, such as Verilog or VHDL.
