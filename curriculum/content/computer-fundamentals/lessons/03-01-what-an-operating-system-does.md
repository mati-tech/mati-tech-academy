---
title: What an operating system does
module: 3
position: 1
minutes: 20
objectives:
  - Describe the main jobs of an operating system
  - Explain processes, memory management and drivers at a high level
  - Open the tool that shows running programs on your system
skills: [operating-system-basics]
sources:
  - title: "Wikipedia: Operating system"
    url: https://en.wikipedia.org/wiki/Operating_system
  - title: "Wikipedia: Device driver"
    url: https://en.wikipedia.org/wiki/Device_driver
---

## Why this matters

Every app you use relies on software you rarely think about: the **operating system** (OS). It decides which program gets the processor, keeps programs from damaging each other, and lets one app work on thousands of different computers. When something freezes or the computer slows down, the OS is where you look.

## The operating system's jobs

An **operating system** is the main software that manages the computer's hardware and provides services to every other program. Common examples:

| Devices | Operating systems |
| --- | --- |
| Desktops and laptops | Windows, macOS, Linux (for example Ubuntu) |
| Phones and tablets | Android, iOS and iPadOS |
| Servers | Mostly Linux, also Windows Server |

The core of the OS is the **kernel**, which talks to the hardware directly. Around it are the parts you see: the desktop, settings, file manager and so on.

### 1. Running programs (processes)

A running program is called a **process**. You may have a browser, a music player and a chat app open at once, but a CPU core can only do one thing at a time. The OS **schedules** processes: it gives each one a tiny slice of processor time and switches between them so quickly that they all seem to run at once. It can also stop a program that has frozen without stopping the others.

### 2. Managing memory

The OS gives each process its own area of RAM and stops programs from reading or overwriting each other's memory. When RAM runs out, it can move less-used data to storage temporarily (called **virtual memory**). That keeps things working but is much slower, which is one reason a computer with too little RAM feels sluggish.

### 3. Talking to devices (drivers)

The OS uses **device drivers** to control the screen, keyboard, Wi-Fi, printer and other hardware. Programs ask the OS to "print this page" or "play this sound", and the OS and its drivers handle the details of each specific device. That's why the same app works with any printer.

### 4. Storing files

The OS organises storage into **files** and **folders** using a **file system**, and controls who may read or change each file.

### 5. The user interface

Finally, the OS gives you a way to use the computer: a **graphical user interface** (windows, icons, menus, touch) or a **command line** where you type commands. You'll try the command line in module 5.

> [!TIP]
> Programs don't talk to hardware directly; they ask the OS. That's a big part of why a program written for Windows doesn't run on macOS without changes: it is asking a different OS for things in a different way.

## Example: what happens when you open a browser

1. You click the browser icon. The OS finds the program on storage.
2. The OS creates a new **process**, gives it memory and copies the program into RAM.
3. The scheduler starts giving the browser CPU time alongside everything else.
4. The browser asks the OS to use the network (via the Wi-Fi driver) and to draw windows on screen (via the graphics driver).

## Try it: see the processes on your computer

| System | Tool | How to open it |
| --- | --- | --- |
| Windows | Task Manager | Press **Ctrl + Shift + Esc** |
| macOS | Activity Monitor | Applications → Utilities → Activity Monitor |
| Linux | System Monitor, or `top` in a terminal | From the app menu, or type `top` (press **q** to quit) |

Sort the list by memory, then by CPU. Which program uses the most of each? Is anything using a lot that you didn't expect?

## Summary

- The OS manages hardware and provides services to all other programs.
- It schedules processes so many programs share the CPU.
- It gives each program its own memory and protects it from others.
- Drivers let the OS control specific devices; the file system organises storage.
- You use the OS through a graphical interface or a command line.

## Key terms

- **Operating system:** The main software that manages the hardware and runs other programs.
- **Kernel:** The core of the OS that controls the hardware directly.
- **Process:** A program that is currently running.
- **Scheduling:** How the OS shares processor time between processes.
- **Virtual memory:** Using storage as overflow when RAM is full.
- **File system:** The way the OS organises data on storage into files and folders.
