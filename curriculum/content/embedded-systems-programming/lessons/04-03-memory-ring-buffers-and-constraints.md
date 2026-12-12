---
title: "Memory, ring buffers and constraints"
module: 4
position: 3
minutes: 30
objectives:
  - Explain flash, SRAM and EEPROM and what goes where
  - Save RAM with const data in flash and by avoiding dynamic allocation
  - Implement and test a ring buffer in C
  - Store settings in EEPROM without wearing it out
skills: [embedded-c-techniques]
sources:
  - title: "Arduino: Memory guide"
    url: https://docs.arduino.cc/learn/programming/memory-guide/
  - title: "Arduino reference: PROGMEM and F()"
    url: https://docs.arduino.cc/language-reference/en/variables/utilities/PROGMEM/
  - title: "Arduino: EEPROM library"
    url: https://docs.arduino.cc/learn/built-in-libraries/eeprom/
---

## Why this matters

With 2 KB of RAM, a few careless strings or a growing `String` can crash a device, not with a clean error but with random resets and garbage values when the stack collides with your data. Knowing where data lives, and using fixed-size structures like ring buffers, is how embedded code stays reliable for years.

## Three kinds of memory (ATmega328P)

| Memory | Size | Keeps data without power? | Holds |
| --- | --- | --- | --- |
| **Flash** | 32 KB (0.5 KB used by the bootloader) | Yes | Program code and constant data |
| **SRAM** | 2 KB | No | Global and static variables, the heap, the stack |
| **EEPROM** | 1 KB | Yes | Small settings and calibration values |

In SRAM, global variables sit at the bottom, the **heap** (for `malloc` or `new`) grows up, and the **stack** (local variables, function calls) grows down. If they meet, memory is silently corrupted.

## Saving RAM

- **Strings in flash:** on AVR, `Serial.println("Hello")` copies the text into RAM at start-up. `Serial.println(F("Hello"))` keeps it in flash. Large constant tables can use `PROGMEM`. (32-bit chips such as Arm and ESP32 keep `const` data in flash automatically.)
- **Small types:** `uint8_t` instead of `int` for values below 256.
- **Avoid dynamic allocation** (`malloc`, `new`, and Arduino's `String` class, which allocates on the heap): repeated allocation and freeing **fragments** the heap until allocations fail. Prefer fixed-size arrays and `char` buffers with `snprintf()`.
- **Watch the compile report** ("Global variables use … bytes of dynamic memory") and leave room for the stack.

## Ring buffers

A **ring buffer** (circular buffer) is a fixed-size queue: a producer adds items at the **head**, a consumer removes them from the **tail**, and both indexes wrap around. It's how serial ports store incoming bytes (an ISR adds, the main loop reads), and it's perfect for sensor samples and event queues. It never allocates memory.

```c
#include <stdio.h>
#include <stdint.h>
#include <stdbool.h>

#define RB_SIZE 8                       /* a power of two makes wrapping cheap */

typedef struct {
    uint8_t data[RB_SIZE];
    volatile uint8_t head;              /* next position to write */
    volatile uint8_t tail;              /* next position to read */
} RingBuffer;

static bool rb_push(RingBuffer *rb, uint8_t value) {
    uint8_t next = (rb->head + 1) & (RB_SIZE - 1);
    if (next == rb->tail) return false; /* full: one slot is kept empty */
    rb->data[rb->head] = value;
    rb->head = next;
    return true;
}

static bool rb_pop(RingBuffer *rb, uint8_t *value) {
    if (rb->head == rb->tail) return false;   /* empty */
    *value = rb->data[rb->tail];
    rb->tail = (rb->tail + 1) & (RB_SIZE - 1);
    return true;
}

static uint8_t rb_count(const RingBuffer *rb) {
    return (uint8_t)((rb->head - rb->tail) & (RB_SIZE - 1));
}

int main(void) {
    RingBuffer rb = {0};
    int accepted = 0;
    for (uint8_t i = 1; i <= 10; i++) accepted += rb_push(&rb, i);
    printf("pushed 10, accepted %d, count %u\n", accepted, rb_count(&rb));

    uint8_t v;
    printf("popped:");
    for (int i = 0; i < 3 && rb_pop(&rb, &v); i++) printf(" %u", v);
    printf("\ncount after 3 pops: %u\n", rb_count(&rb));

    rb_push(&rb, 42); rb_push(&rb, 43);           /* indexes wrap around here */
    printf("drain:");
    while (rb_pop(&rb, &v)) printf(" %u", v);
    printf("\nempty now: %s\n", rb_count(&rb) == 0 ? "yes" : "no");
    return 0;
}
```

Output:

```text
pushed 10, accepted 7, count 7
popped: 1 2 3
count after 3 pops: 4
drain: 4 5 6 7 42 43
empty now: yes
```

With 8 slots it holds 7 items: one slot stays empty so that "full" (`next == tail`) and "empty" (`head == tail`) can be told apart. Items 8, 9 and 10 were rejected when it was full; a real design decides whether to drop new data (as here), overwrite the oldest, or signal an error. With exactly one producer (such as an ISR) and one consumer, and single-byte indexes on AVR, this design needs no interrupt locking, because each side only writes its own index.

## EEPROM

EEPROM keeps values when power is off, for settings or calibration:

```cpp
#include <EEPROM.h>

struct Settings { uint8_t version; uint16_t threshold; };

void saveSettings(const Settings &s) { EEPROM.put(0, s); }
void loadSettings(Settings &s) {
  EEPROM.get(0, s);
  if (s.version != 1) { s = {1, 500}; }    // first boot or old layout: use defaults
}
```

EEPROM cells survive about **100,000 writes** each. Write only when a value changes (`EEPROM.update()` and `EEPROM.put()` skip unchanged bytes), never in every pass of `loop()`. Add a version number (and ideally a checksum) so you can detect blank or corrupted data.

## Common mistakes

- **Many `String` objects** built in `loop()`, fragmenting the heap.
- **Large local arrays** (such as `char buf[1024]`) overflowing the stack.
- **Writing EEPROM continuously** and wearing it out within days.
- **Ring buffer bugs**: forgetting to wrap, or no full check, overwriting unread data.

## Try it

1. A sketch prints 40 different messages of about 30 characters each. Roughly how much RAM do they use without `F()`, and how much with it?
2. Change the ring buffer to overwrite the oldest item when full, and describe what output you'd expect for the first test (push 1–10).

Possible answers: 1. About 40 × 31 ≈ 1,240 bytes (including the terminating zeros), more than half of the 2 KB; with `F()` almost none. 2. In `rb_push`, when `next == tail`, first advance `tail` (dropping the oldest), then write. After pushing 1–10 into 7 usable slots, the buffer holds 4 to 10, and the first three pops return 4, 5 and 6.

## Summary

- Flash holds code and constants, SRAM holds variables, heap and stack, EEPROM holds settings.
- Save RAM with `F()`/`PROGMEM`, small types and no dynamic allocation in long-running code.
- Ring buffers are fixed-size queues with wrapping head and tail; perfect between ISRs and the main loop.
- Write EEPROM rarely, with versioning.

## Key terms

- **Flash memory:** Non-volatile memory for programs.
- **SRAM:** Volatile working memory.
- **EEPROM:** Non-volatile memory for small data, with limited write cycles.
- **Heap fragmentation:** Free memory split into pieces too small to use.
- **Ring buffer:** A fixed-size circular queue.
- **Stack overflow:** The stack growing into other memory.
