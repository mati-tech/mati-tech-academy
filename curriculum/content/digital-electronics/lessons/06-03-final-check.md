---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Design a small digital system end to end
  - Show the course outcomes in a final quiz
skills: [digital-logic-design, sequential-circuit-design, hardware-interfacing-hdl]
sources:
  - title: "All About Circuits: Digital textbook"
    url: https://www.allaboutcircuits.com/textbook/digital/
  - title: "HDLBits: Verilog practice problems"
    url: https://hdlbits.01xz.net/wiki/Main_Page
---

## You've reached the end

You can now work with digital hardware: apply Ohm's law and number systems; design and simplify logic with gates, Boolean algebra and Karnaugh maps; build adders, multiplexers and decoders; explain CMOS and logic levels; design flip-flop circuits, counters and state machines; reason about timing, metastability and memory; connect buttons, LEDs and loads safely; and describe hardware in Verilog for an FPGA. The final quiz checks the ideas; the capstone asks you to build a working system.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Explain logic levels; use V = I × R; convert binary, hex and two's complement |
| 2. Combinational logic | Write truth tables; simplify with Boolean laws and K-maps; build from NAND |
| 3. Building blocks | Design adders and detect overflow; use MUXes, decoders and encoders; explain CMOS and families |
| 4. Sequential logic | Use D flip-flops; build registers, counters and shift registers; design Moore and Mealy FSMs |
| 5. Real circuits | Calculate f_max and slack; synchronise inputs; choose memory; debounce and drive loads |
| 6. Programmable logic | Explain LUT-based FPGAs and the design flow; write Verilog modules and testbenches |

## Design a system end to end

Before the quiz, think through a **reaction timer**: press a button when an LED lights, and show your reaction time in milliseconds on four seven-segment digits.

- **Inputs**: a debounced, synchronised button (two flip-flops plus a stable-time filter).
- **Timing**: a prescaler turning a 50 MHz clock into 1 kHz ticks; a BCD counter (four mod-10 digits) counting ms.
- **Control**: an FSM with states IDLE, RANDOM_WAIT, LED_ON (counting), SHOW_RESULT and TOO_EARLY.
- **Outputs**: seven-segment decoders and multiplexed digits (a 2-bit counter selects which digit is lit, fast enough to look steady), and an LED with a series resistor.
- **Check**: simulate each block with a testbench, then check timing slack after synthesis.

## Where to go next

- **Courses here:** Computer Architecture, Embedded Systems Fundamentals, C Programming, Firmware Development and Hardware Design with HDLs (when published).
- **Practice:** HDLBits problems, a low-cost iCE40 or Gowin FPGA board with open-source tools, or 74HC chips on a breadboard.
- **Books:** *Digital Design and Computer Architecture* (Harris and Harris) and *The Elements of Computing Systems* (Nand2Tetris).

## Key terms

- **Truth table:** Outputs for every input combination.
- **Karnaugh map:** A grid for simplifying Boolean functions.
- **D flip-flop:** Edge-triggered storage of one bit.
- **Finite state machine:** States and transitions driven by a clock.
- **Setup time:** Required input stability before the clock edge.
- **FPGA:** Reconfigurable logic built from LUTs, flip-flops and routing.
