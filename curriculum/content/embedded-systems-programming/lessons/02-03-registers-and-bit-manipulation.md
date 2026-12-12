---
title: Registers and bit manipulation
module: 2
position: 3
minutes: 30
objectives:
  - Explain what hardware registers are
  - Set, clear, toggle and test bits with bitwise operators
  - Use fixed-width integer types
  - Control and read pins through AVR registers
skills: [embedded-c-techniques]
sources:
  - title: "Microchip: ATmega328P datasheet (I/O ports)"
    url: https://www.microchip.com/en-us/product/ATmega328P
  - title: "avr-libc: avr/io.h and util/delay.h"
    url: https://avrdudes.github.io/avr-libc/avr-libc-user-manual/
  - title: "cppreference: Fixed width integer types"
    url: https://en.cppreference.com/w/c/types/integer
---

## Why this matters

Every peripheral on a microcontroller (pins, timers, the ADC, serial ports) is controlled by **registers**: special memory addresses where each **bit** means something. Arduino functions hide them, but drivers, datasheets, performance-critical code and every other microcontroller family require you to work with bits directly. It's the core skill of embedded C.

## Fixed-width types

On embedded systems, the size of `int` varies (16 bits on AVR, 32 on Arm). Use the types from `<stdint.h>`, whose size is guaranteed:

| Type | Size | Range |
| --- | --- | --- |
| `uint8_t` | 8 bits | 0 to 255 |
| `int8_t` | 8 bits | −128 to 127 |
| `uint16_t` | 16 bits | 0 to 65,535 |
| `uint32_t` | 32 bits | 0 to 4,294,967,295 |

An 8-bit register is a `uint8_t`.

## The four bit operations

With bit number `n` (0 is the rightmost) and the mask `(1u << n)`:

| Operation | Code | Effect |
| --- | --- | --- |
| Set | `reg |= (1u << n);` | Bit n becomes 1, others unchanged |
| Clear | `reg &= ~(1u << n);` | Bit n becomes 0, others unchanged |
| Toggle | `reg ^= (1u << n);` | Bit n flips |
| Test | `if (reg & (1u << n))` | True if bit n is 1 |

Run this on your computer to see them:

```c
#include <stdio.h>
#include <stdint.h>

static void print_bits(const char *label, uint8_t v) {
    printf("%-10s ", label);
    for (int i = 7; i >= 0; i--) putchar((v >> i) & 1 ? '1' : '0');
    printf("  (0x%02X)\n", v);
}

int main(void) {
    uint8_t reg = 0x00;
    print_bits("start", reg);
    reg |= (1u << 5);          print_bits("set 5", reg);
    reg |= (1u << 0) | (1u << 2); print_bits("set 0,2", reg);
    reg &= (uint8_t)~(1u << 2); print_bits("clear 2", reg);
    reg ^= (1u << 7);          print_bits("toggle 7", reg);
    printf("bit 5 is %s\n", (reg & (1u << 5)) ? "set" : "clear");

    uint8_t status = 0xB4;     /* extract bits 4..6 as a 3-bit field */
    uint8_t field = (status >> 4) & 0x07;
    printf("bits 4..6 of 0x%02X = %u\n", status, field);
    return 0;
}
```

Output:

```text
start      00000000  (0x00)
set 5      00100000  (0x20)
set 0,2    00100101  (0x25)
clear 2    00100001  (0x21)
toggle 7   10100001  (0xA1)
bit 5 is set
bits 4..6 of 0xB4 = 3
```

The cast `(uint8_t)~(1u << 2)` keeps the mask 8 bits wide and avoids compiler warnings. **Shift and mask** (`(v >> 4) & 0x07`) extracts a group of bits, a common way to read fields from sensor registers.

## Pins through registers (AVR)

On the ATmega328P, each group of pins (a **port**) has three registers. The Uno's digital pins 8–13 are port B: pin 13 is bit 5 of port B.

| Register | Meaning |
| --- | --- |
| `DDRB` | Data Direction: 1 = output, 0 = input |
| `PORTB` | For outputs: 1 = HIGH. For inputs: 1 = enable pull-up |
| `PINB` | Read the current pin levels |

Blink without the Arduino library, in plain AVR C:

```cpp
#define F_CPU 16000000UL
#include <avr/io.h>
#include <util/delay.h>

int main(void) {
    DDRB |= (1 << DDB5);              // pin 13 (PB5) as output
    while (1) {
        PORTB ^= (1 << PORTB5);       // toggle the LED
        _delay_ms(500);
    }
}
```

And reading pin 8 (PB0) with its pull-up enabled: `DDRB &= ~(1 << DDB0); PORTB |= (1 << PORTB0); bool pressed = !(PINB & (1 << PINB0));`

Register access is much faster than `digitalWrite()` (a single instruction versus dozens), and lets you change several pins **at the same instant**. The cost is portability: the names and bit numbers are specific to this chip, so always check the datasheet's pin mapping.

## Common mistakes

- **`reg = (1 << 5);`** instead of `|=`, which clears every other bit.
- **`reg & 1 << n == 0`** without parentheses: operator precedence makes it wrong. Write `(reg & (1u << n)) == 0`.
- **Using `int`** for registers and sizes that must be exact.
- **Shifting beyond the type's width** (`1 << 16` on a 16-bit `int` is undefined); use `1UL << n` for wide values.

## Try it

1. Starting from `reg = 0xFF`, which single statement clears bits 0 and 7 only? What's the result?
2. A sensor's status byte is `0x5A`. Is bit 3 set? What value do bits 4 to 7 hold?

Possible answers: 1. `reg &= (uint8_t)~((1u << 0) | (1u << 7));` gives `0x7E` (01111110). 2. 0x5A = 01011010; bit 3 is 1, so yes. Bits 4–7 are `0x5A >> 4 = 5`.

## Summary

- Registers are memory addresses whose bits control hardware.
- Use `uint8_t`, `uint16_t` and friends for exact sizes.
- Set `|=`, clear `&= ~`, toggle `^=`, test `&`; shift and mask for fields.
- AVR pins use DDRx, PORTx and PINx; register code is fast but chip-specific.

## Key terms

- **Register:** A hardware memory location that controls or reports the state of a peripheral.
- **Bit mask:** A value with selected bits set, used to change or test those bits.
- **Bitwise operators:** `&`, `|`, `^`, `~`, `<<`, `>>`.
- **Port:** A group of pins controlled by the same registers.
- **Datasheet:** The manufacturer's technical reference for a chip.
