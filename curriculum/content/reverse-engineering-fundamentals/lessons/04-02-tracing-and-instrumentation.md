---
title: Tracing and instrumentation
module: 4
position: 2
minutes: 30
objectives:
  - Trace system calls with strace
  - Trace library calls with ltrace
  - Know dynamic instrumentation tools
skills: [binary-dynamic-analysis]
sources:
  - title: "strace"
    url: https://strace.io/
  - title: "Frida"
    url: https://frida.re/
  - title: "Sysinternals Process Monitor"
    url: https://learn.microsoft.com/en-us/sysinternals/downloads/procmon
---

## Why this matters

Everything a program does to the outside world (opening files, connecting to servers, starting processes) goes through the operating system. **Tracing** those interactions gives a behavioural summary in seconds, often answering "what does this do?" before you read any code. **Instrumentation** goes further, inserting your own code into a running program to log or change what it does.

## System call tracing with strace

A small program you've been asked to assess (it claims to "check for updates"):

```c
// file: upd.c
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/socket.h>

int main(void) {
    FILE *cfg = fopen("app.conf", "r");
    char line[64] = "server=127.0.0.1";
    if (cfg && fgets(line, sizeof line, cfg)) line[strcspn(line, "\n")] = 0;
    if (cfg) fclose(cfg);
    FILE *log = fopen("update.log", "a");
    fprintf(log, "checking for updates (%s)\n", line);
    fclose(log);
    int s = socket(AF_INET, SOCK_STREAM, 0);
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(8443)};
    inet_pton(AF_INET, "127.0.0.1", &a.sin_addr);
    if (connect(s, (struct sockaddr *)&a, sizeof a) < 0) puts("update server unreachable");
    close(s);
    return 0;
}
```

```text
execve("./upd", ["./upd"], 0x7fff780e9068 /* 273 vars */) = 0
openat(AT_FDCWD, "app.conf", O_RDONLY)  = -1 ENOENT (No such file or directory)
openat(AT_FDCWD, "update.log", O_WRONLY|O_CREAT|O_APPEND, 0666) = 3
write(3, "checking for updates (server=127"..., 40) = 40
socket(AF_INET, SOCK_STREAM, IPPROTO_IP) = 3
connect(3, {sa_family=AF_INET, sin_port=htons(8443), sin_addr=inet_addr("127.0.0.1")}, 16) = -1 ECONNREFUSED (Connection refused)
write(1, "update server unreachable\n", 26) = 26
+++ exited with 0 +++
```

In a few lines we learn: it executed as `./upd`, looked for `app.conf` (missing), appended to `update.log`, and tried to connect to 127.0.0.1 port 8443, which was refused. Useful options:

- `-f` follows child processes and threads; `-e trace=file,network,process` filters by category;
- `-s 200` shows longer strings; `-o out.txt` writes to a file; `-t`/`-T` add timestamps and durations;
- `-c` prints a summary table of calls, counts and errors.

## Library call tracing

**ltrace** shows calls into shared libraries (`strcmp("TESTKEYS", "...")`, `getenv("HOME")`), which can reveal comparisons and decrypted strings directly. It works only for dynamically linked calls, and modern hardening (full RELRO, `-z now`) can limit it. `uftrace`, `bpftrace` (`uprobe`s) and Frida are more robust alternatives.

On Windows, **Process Monitor** (file, registry, process and network events), API Monitor and ETW-based tools play the same role; on macOS, `dtruss` and Endpoint Security tools.

## Dynamic instrumentation

**Frida** injects a JavaScript engine into a process (Linux, Windows, macOS, Android, iOS) so you can hook functions:

```text
// frida -f ./crk -l hook.js -- TESTKEYS
Interceptor.attach(Module.getExportByName(null, "strlen"), {
  onEnter(args) { console.log("strlen(" + JSON.stringify(args[0].readUtf8String()) + ")"); },
  onLeave(ret)  { console.log("  -> " + ret.toInt32()); }
});
```

Other approaches: **LD_PRELOAD** to replace library functions (lesson 4.3), **Intel Pin** and **DynamoRIO** for instruction-level instrumentation (coverage, taint tracking), and emulators such as **Unicorn** and **Qiling** to run code fragments without the full program or OS.

## Behavioural sandboxes

Automated sandboxes (CAPE, Cuckoo-style systems, commercial ones) run samples in instrumented VMs and report file, registry, process and network activity, with screenshots. They're fast for triage, but malware may detect them or wait before acting, so a clean sandbox report isn't proof of innocence.

## Common mistakes

- **Tracing without filters**, drowning in output.
- **Forgetting `-f`** and missing child processes.
- **Running untrusted samples with real network access.**
- **Assuming no network activity means harmless**: the program may be waiting for a date, a trigger or a check.

## Try it

A binary seems to do nothing when run. How could tracing explain why?

Possible answer: run `strace -f -s 200 -o trace.txt ./sample` in an isolated VM and look at the last calls: it may check for a file, environment variable or mutex-like lock and exit; detect a debugger or VM (reading `/proc/self/status`, `/sys/class/dmi/id/product_name`); `nanosleep` for a long time; fail a DNS lookup or `connect`; or fork a child that keeps running (visible with `-f`). Each finding suggests what to provide or patch next.

## Summary

- strace shows system calls (files, network, processes) and is the quickest behavioural summary on Linux.
- ltrace, uftrace and bpftrace show library calls; Process Monitor and API Monitor do this on Windows.
- Frida, LD_PRELOAD, Pin and emulators let you hook and change behaviour; sandboxes automate triage but can be evaded.

## Key terms

- **System call:** A request from a program to the kernel.
- **strace / ltrace:** Linux tracers for system and library calls.
- **Dynamic instrumentation:** Inserting code into a running program.
- **Hook:** Code that intercepts a function call.
- **Sandbox:** An instrumented environment for running samples safely.
