---
title: Embedded real-time systems in cars
module: 1
position: 3
minutes: 45
objectives:
  - Explain real-time requirements
  - Write deterministic control loops
  - Handle resources on microcontrollers
skills: [automotive-software-development]
sources:
  - title: "Kopetz: Real-Time Systems, Design Principles for Distributed Embedded Applications (2nd edition)"
    url: https://doi.org/10.1007/978-1-4419-8237-7
  - title: "ARM CMSIS-DSP: fixed-point (Q15/Q31) functions"
    url: https://arm-software.github.io/CMSIS-DSP/latest/
  - title: "MISRA C:2023 guidelines"
    url: https://misra.org.uk/product/misra-c2023/
---

## Why this matters

Most vehicle functions are **control loops** running on microcontrollers: read sensors, compute, drive actuators, every 1, 5 or 10 milliseconds, for 15 years, without fail. A late result can be as wrong as a wrong result: an airbag that fires 50 ms late, or a motor controller that misses its cycle, is a failure. Automotive ECUs also have tight resources (kilobytes to a few megabytes of RAM, no dynamic memory allocation in safety code, sometimes no floating-point unit), so embedded engineers write code that is predictable, bounded and robust to bad inputs.

## Real-time requirements

- **Hard real-time**: missing a deadline is a failure (braking, airbag, motor control).
- **Firm / soft real-time**: occasional misses degrade quality (display updates, audio).
- **Periodic tasks** with fixed rates (1 ms current control, 10 ms speed control, 100 ms diagnostics) and **event-driven** tasks (interrupts from sensors or networks).
- **Determinism**: bounded execution time, no unbounded loops, static memory, no recursion, careful interrupt use; scheduled by a real-time operating system (AUTOSAR OS, based on OSEK) with fixed priorities (lesson 3.2).
- **Watchdogs** reset the ECU if software stops servicing them; **safe states** define what happens on errors.

## A fixed-point control loop

Many ECUs use **fixed-point arithmetic**: integers representing fractions (Q15 uses 15 fractional bits, so 1.0 ≈ 32767). The example is a motor speed controller in C: a proportional-integral (PI) controller in Q15 with **saturation** (clamping to actuator limits) and **anti-windup** (the integral stops growing while the output is saturated), run at 1 kHz against a simple motor model, compared with the same controller in floating point:

```c
#include <stdio.h>
#include <stdint.h>

#define Q15_ONE 32767
static int16_t sat16(int32_t x) { return (int16_t)(x > 32767 ? 32767 : (x < -32768 ? -32768 : x)); }

typedef struct { int16_t kp, ki; int32_t integ; } pi_q15_t;      /* gains in Q15, integrator in Q15 */
static int16_t pi_q15_step(pi_q15_t *c, int16_t setpoint, int16_t measured, int *saturated) {
    int32_t err = (int32_t)setpoint - measured;                     /* Q15 */
    int32_t p = (c->kp * err) >> 15;
    int32_t candidate = c->integ + ((c->ki * err) >> 15);
    int32_t out = p + candidate;
    *saturated = (out > Q15_ONE || out < -Q15_ONE);
    if (!*saturated) c->integ = candidate;                          /* anti-windup: integrate only when not saturated */
    return sat16(out > Q15_ONE ? Q15_ONE : (out < -Q15_ONE ? -Q15_ONE : out));
}

typedef struct { float kp, ki, integ; } pi_f_t;
static float pi_f_step(pi_f_t *c, float sp, float meas) {
    float err = sp - meas, cand = c->integ + c->ki * err, out = c->kp * err + cand;
    if (out > 1.0f) out = 1.0f; else if (out < -1.0f) out = -1.0f; else c->integ = cand;
    return out;
}

int main(void) {
    pi_q15_t cq = { (int16_t)(0.8 * 32767), (int16_t)(0.02 * 32767), 0 };
    pi_f_t cf = { 0.8f, 0.02f, 0.0f };
    float speed_q = 0.0f, speed_f = 0.0f;                           /* normalised motor speed, 1.0 = maximum */
    int sat_cycles = 0, max_err_q = 0;
    for (int t = 0; t <= 600; t++) {                                /* 600 cycles at 1 kHz = 0.6 s */
        float setpoint = (t < 300) ? 0.95f : 0.4f;                  /* driver request changes at 0.3 s */
        float load = (t >= 450) ? 0.05f : 0.0f;                     /* load torque appears at 0.45 s */
        int sat;
        int16_t u_q = pi_q15_step(&cq, (int16_t)(setpoint * 32767), (int16_t)(speed_q * 32767), &sat);
        sat_cycles += sat;
        float u_f = pi_f_step(&cf, setpoint, speed_f);
        speed_q += 0.02f * ((float)u_q / 32767.0f - speed_q - load);   /* first-order motor model */
        speed_f += 0.02f * (u_f - speed_f - load);
        int diff = (int)((speed_q - speed_f) * 1e6f); if (diff < 0) diff = -diff; if (diff > max_err_q) max_err_q = diff;
        if (t % 100 == 0)
            printf("t=%3d ms  setpoint %.2f  speed fixed-point %.4f  float %.4f  command %6d (Q15)\n", t, setpoint, speed_q, speed_f, u_q);
    }
    printf("cycles with saturated output: %d; largest fixed vs float speed difference: %.6f\n", sat_cycles, max_err_q / 1e6);
    return 0;
}
```

```text
t=  0 ms  setpoint 0.95  speed fixed-point 0.0156  float 0.0156  command  25523 (Q15)
t=100 ms  setpoint 0.95  speed fixed-point 0.8268  float 0.8275  command  31974 (Q15)
t=200 ms  setpoint 0.95  speed fixed-point 0.9470  float 0.9479  command  31430 (Q15)
t=300 ms  setpoint 0.40  speed fixed-point 0.9429  float 0.9437  command  16373 (Q15)
t=400 ms  setpoint 0.40  speed fixed-point 0.4708  float 0.4715  command  12579 (Q15)
t=500 ms  setpoint 0.40  speed fixed-point 0.3808  float 0.3815  command  13872 (Q15)
t=600 ms  setpoint 0.40  speed fixed-point 0.3905  float 0.3912  command  14639 (Q15)
cycles with saturated output: 0; largest fixed vs float speed difference: 0.000844
```

The fixed-point controller tracks the speed request and the load step almost exactly like the floating-point version: differences come only from rounding, small enough to ignore. In this run the command stayed just below the actuator limit (0 saturated cycles, peaking near 32,000 of 32,767), so saturation and anti-windup never had to act; they're there for larger steps, higher gains or heavy loads, where an unclamped command would overflow and an integrator left running during saturation would build up and cause overshoot. Safety code includes such protections even when normal runs don't need them. Everything is bounded: fixed arrays, no allocation, the same instructions every cycle.

## Coding for ECUs

- Follow **MISRA C** (or AUTOSAR C++14 / MISRA C++:2023 guidelines) to avoid undefined behaviour and risky constructs; check with static analysers.
- Use fixed-width types (`int16_t`, `uint32_t`), explicit casts and saturation; check every division and array index.
- No dynamic memory after initialisation; stack sizes measured; interrupt handlers short.
- Measure **worst-case execution time** (WCET) on the target, not on a PC.
- Handle invalid sensor values (plausibility checks) and define safe states.

## Common mistakes

- **Integer overflow** in fixed-point maths without saturation.
- **Integrator windup** in controllers.
- **Unbounded loops** or waiting on hardware without timeouts.
- **Floating point on an MCU without an FPU**, blowing the timing budget.
- **Testing timing on a PC** instead of the target.

## Try it

A 1 ms motor control task sometimes takes 1.3 ms when a diagnostic request arrives. What could be wrong and how would you fix it?

Possible answer: the diagnostic handling probably runs at the same or higher priority, or in an interrupt, and steals CPU time (or the control task waits on a shared resource such as a lock or flash access). Move diagnostic work to a lower-priority task, keep the interrupt handler minimal, use priority ceiling for shared resources, measure the control task's WCET on the target and verify the schedule (lesson 3.2), and configure a deadline monitor that triggers a safe reaction if the control task overruns.

## Summary

- Vehicle control software runs periodic real-time tasks where deadlines matter as much as results.
- Fixed-point arithmetic with saturation and anti-windup gives predictable, efficient controllers on microcontrollers.
- Deterministic code follows MISRA-style rules, avoids dynamic memory and unbounded work, and is measured on the target.

## Key terms

- **Hard real-time:** Missing a deadline is a system failure.
- **Fixed-point:** Representing fractions with scaled integers.
- **Saturation:** Clamping a value to its allowed range.
- **Anti-windup:** Preventing a controller's integral term from growing while output is limited.
- **WCET:** Worst-case execution time.
