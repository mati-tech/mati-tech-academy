---
title: "Digital inputs, pull-ups and debouncing"
module: 2
position: 2
minutes: 30
objectives:
  - Read buttons and switches with digitalRead()
  - Explain floating inputs and use pull-up resistors
  - Detect button presses as edges rather than levels
  - Debounce mechanical switches in software
skills: [microcontroller-io]
sources:
  - title: "Arduino: Digital pins (INPUT_PULLUP)"
    url: https://docs.arduino.cc/learn/microcontrollers/digital-pins/
  - title: "Arduino: Debounce example"
    url: https://docs.arduino.cc/built-in-examples/digital/Debounce/
---

## Why this matters

Buttons look trivial, but they're the classic source of bugs: random readings, one press counted five times, actions repeating while the button is held. Getting inputs right teaches three ideas that apply to every sensor: defined voltage levels, detecting changes, and filtering noise.

## Reading a pin

```cpp
pinMode(2, INPUT);
int state = digitalRead(2);   // HIGH or LOW
```

## Floating inputs and pull-ups

An input pin connected to nothing is **floating**: it picks up electrical noise and reads random HIGHs and LOWs. A button only connects the pin to something while pressed, so when released the pin floats, unless you add a **pull-up** (or pull-down) resistor that holds it at a defined level.

The ATmega328P has built-in pull-up resistors (roughly 20–50 kΩ):

```cpp
pinMode(2, INPUT_PULLUP);
```

Wire the button between **pin 2 and GND**:

- released: the pull-up holds the pin at 5 V → `HIGH`;
- pressed: the button connects it to GND → `LOW`.

So with `INPUT_PULLUP`, **pressed reads LOW** (active-low). Name it clearly:

```cpp
bool isPressed() { return digitalRead(2) == LOW; }
```

## Levels and edges

"Is the button pressed?" is a **level**. "Was the button just pressed?" is an **edge** (a change from released to pressed). For counting presses or toggling a light, you need edges:

```cpp
bool lastPressed = false;
int count = 0;

void loop() {
  bool pressed = digitalRead(2) == LOW;
  if (pressed && !lastPressed) {     // rising edge of "pressed"
    count++;
  }
  lastPressed = pressed;
}
```

## Bouncing

Mechanical contacts **bounce**: for a few milliseconds after pressing (and releasing), they make and break contact many times. The code above may count one press as 3 or 10. Fix it by **debouncing**: accept a new state only after it has stayed the same for some time (commonly 20–50 ms):

```cpp
const int BUTTON = 2;
const unsigned long DEBOUNCE_MS = 30;

bool stableState = HIGH;          // debounced reading
bool lastReading = HIGH;
unsigned long lastChange = 0;
int presses = 0;

void setup() {
  pinMode(BUTTON, INPUT_PULLUP);
  Serial.begin(115200);
}

void loop() {
  bool reading = digitalRead(BUTTON);
  if (reading != lastReading) {      // input changed: restart the timer
    lastChange = millis();
    lastReading = reading;
  }
  if (millis() - lastChange >= DEBOUNCE_MS && reading != stableState) {
    stableState = reading;           // stable long enough: accept it
    if (stableState == LOW) {        // pressed (active-low)
      presses++;
      Serial.println(presses);
    }
  }
}
```

`millis()` returns the milliseconds since start-up; lesson 3.3 explains it fully. Hardware debouncing (a small capacitor and resistor) is also possible, but software is free and flexible. Libraries such as Bounce2 wrap this logic.

## Common mistakes

- **No pull-up or pull-down**, giving random readings.
- **Assuming pressed = HIGH** with `INPUT_PULLUP`.
- **Acting on levels** when you need edges: a toggle flickers while the button is held.
- **Debouncing with `delay()`**, which freezes everything else.

## Try it

1. Make each press toggle an LED on pin 13 (on, off, on…).
2. Add a second button that resets the counter to zero.

Possible answers: 1. Keep `bool ledOn = false;` and, where `presses++` is, add `ledOn = !ledOn; digitalWrite(13, ledOn ? HIGH : LOW);` (with `pinMode(13, OUTPUT)` in setup). 2. Duplicate the debounce variables for the second button (or write a small struct and a function to debounce any button), and set `presses = 0` on its press.

## Summary

- Inputs must never float: use `INPUT_PULLUP` (pressed reads LOW) or an external resistor.
- Detect edges (changes) for counting and toggling.
- Debounce by accepting a change only after it's stable for 20–50 ms, without `delay()`.

## Key terms

- **Floating input:** An unconnected input with an undefined level.
- **Pull-up resistor:** A resistor holding a line HIGH when nothing drives it LOW.
- **Edge:** A change of a signal between levels.
- **Contact bounce:** Rapid on/off transitions when a mechanical switch changes state.
- **Debouncing:** Filtering out bounce to get one clean transition.
