---
title: Introduction to Verilog
module: 6
position: 2
minutes: 30
objectives:
  - Describe combinational logic in Verilog
  - Describe registers and FSMs with always blocks
  - Write a simple testbench
skills: [hardware-interfacing-hdl]
sources:
  - title: "Icarus Verilog"
    url: https://steveicarus.github.io/iverilog/
  - title: "HDLBits: Verilog practice problems"
    url: https://hdlbits.01xz.net/wiki/Main_Page
  - title: "EDA Playground"
    url: https://www.edaplayground.com/
---

## Why this matters

Verilog (and its extension SystemVerilog) is the most widely used hardware description language in industry. With it you describe circuits as text, simulate them and synthesise them onto an FPGA or into a chip. Everything from earlier lessons (gates, adders, counters, FSMs) can be written in a few lines.

You can run every example here for free in a browser on **EDA Playground** or practise on **HDLBits**, or locally with **Icarus Verilog** (`iverilog` and `vvp`).

## Modules and combinational logic

A **module** is a block with ports. `assign` describes combinational logic that's always active:

```verilog
module full_adder (
    input  wire a, b, cin,
    output wire sum, cout
);
    assign sum  = a ^ b ^ cin;
    assign cout = (a & b) | (cin & (a ^ b));
endmodule

module adder8 (
    input  wire [7:0] x, y,
    output wire [7:0] s,
    output wire       carry
);
    assign {carry, s} = x + y;      // synthesis builds the adder (using the carry chain)
endmodule
```

Vectors like `[7:0]` are buses; `{carry, s}` concatenates them into 9 bits. Combinational logic can also use `always @(*)` with `case` statements; then every output must be assigned in every branch, or synthesis infers an unwanted **latch**.

## Sequential logic

Flip-flops are described with `always @(posedge clk)` and **non-blocking** assignments (`<=`), which all update together at the clock edge, just like real flip-flops:

```verilog
module blink #(parameter integer HALF_PERIOD = 25_000_000) (   // 0.5 s at 50 MHz
    input  wire clk,
    input  wire rst,
    output reg  led
);
    reg [24:0] count;
    always @(posedge clk) begin
        if (rst) begin
            count <= 0;
            led   <= 1'b0;
        end else if (count == HALF_PERIOD - 1) begin
            count <= 0;
            led   <= ~led;              // toggle every half period: 1 Hz blink
        end else begin
            count <= count + 1;
        end
    end
endmodule
```

This is the counter from the Try it in lesson 4.2, as hardware. Rule of thumb: use `=` in combinational `always @(*)` blocks and `<=` in clocked blocks, and never mix them in one block.

## A state machine

The `101` detector from lesson 4.3:

```verilog
module detect101 (
    input  wire clk, rst, din,
    output wire found
);
    localparam S0 = 2'd0, S1 = 2'd1, S2 = 2'd2, S3 = 2'd3;
    reg [1:0] state, next;

    always @(posedge clk)                 // state register
        if (rst) state <= S0; else state <= next;

    always @(*) begin                     // next-state logic
        case (state)
            S0: next = din ? S1 : S0;
            S1: next = din ? S1 : S2;
            S2: next = din ? S3 : S0;
            S3: next = din ? S1 : S2;
            default: next = S0;           // recover from any unexpected state
        endcase
    end

    assign found = (state == S3);         // Moore output
endmodule
```

## A testbench

A **testbench** is a module with no ports that drives inputs and checks outputs in simulation. It uses features that aren't synthesisable, such as delays (`#5`) and `$display`:

```verilog
`timescale 1ns/1ps
module tb;
    reg clk = 0, rst = 1, din = 0;
    wire found;
    detect101 dut (.clk(clk), .rst(rst), .din(din), .found(found));

    always #5 clk = ~clk;                 // 100 MHz clock

    reg [10:0] pattern = 11'b10101100101;
    integer i;
    initial begin
        @(negedge clk) rst = 0;
        for (i = 10; i >= 0; i = i - 1) begin
            din = pattern[i];
            @(posedge clk); #1;
            $display("t=%0t din=%b found=%b", $time, din, found);
        end
        $finish;
    end
endmodule
```

Run it with `iverilog -o sim detect101.v tb.v && vvp sim`. You should see `found=1` after the 3rd, 5th and 11th bits, matching the Python model in lesson 4.3. Add `$dumpfile("wave.vcd"); $dumpvars;` and open the file in **GTKWave** to see waveforms.

## Common mistakes

- **Blocking `=` in clocked blocks**, giving simulation that doesn't match hardware.
- **Incomplete `case` or `if` in combinational blocks**, inferring latches.
- **Using `#` delays or `initial` in synthesisable code** (most FPGAs ignore or reject them).
- **Width mismatches** (assigning 9 bits to 8) without noticing warnings.
- **No reset** for state registers.

## Try it

Write a Verilog module for a 4-to-1 multiplexer with inputs `d[3:0]`, select `s[1:0]` and output `y`.

Possible answer:

```verilog
module mux4 (input wire [3:0] d, input wire [1:0] s, output wire y);
    assign y = d[s];
endmodule
```

## Summary

- Verilog modules describe hardware: `assign` and `always @(*)` for combinational logic, `always @(posedge clk)` with `<=` for flip-flops.
- FSMs separate the state register from next-state and output logic, with a `default` for recovery.
- Testbenches drive inputs in simulation; run them with Icarus Verilog, EDA Playground or vendor tools.

## Key terms

- **Module:** A Verilog hardware block with ports.
- **Continuous assignment:** `assign`, combinational logic that's always active.
- **Non-blocking assignment:** `<=`, updates registers together at the clock edge.
- **Inferred latch:** Unintended storage from incomplete combinational logic.
- **Testbench:** Simulation-only code that stimulates and checks a design.
