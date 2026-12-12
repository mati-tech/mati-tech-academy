---
title: Find and fix memory-safety bugs
kind: homework
submit: text
points: 15
minutes: 90
---

## Task

The program below has several memory-safety bugs. Work only on your own machine.

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *make_greeting(const char *name) {
    char *g = malloc(strlen(name) + 7);           /* "Hello, " is 7 characters */
    strcpy(g, "Hello, ");
    strcat(g, name);
    return g;
}

int main(int argc, char **argv) {
    char nick[8];
    int scores[5];
    for (int i = 0; i <= 5; i++) scores[i] = i * 10;
    strcpy(nick, argc > 1 ? argv[1] : "player");
    char *g = make_greeting(nick);
    free(g);
    printf("%s (%d)\n", g, scores[0]);
    return 0;
}
```

1. Find **at least four** bugs by reading the code. For each, name the bug class (out-of-bounds write, off-by-one, use-after-free…) and explain what could happen.
2. Compile with `-g -fsanitize=address,undefined` and run it with no argument and with a long argument. Include the first lines of each sanitizer report and match them to your list.
3. Fix all the bugs and show that the sanitizer runs are clean.
4. Compile the fixed program normally and check its protections with `readelf` (stack executable or not, RELRO, PIE). Explain each.
5. Explain in a paragraph why mitigations (canaries, NX, ASLR) don't replace fixing bugs.

## What to hand in

Your bug list, sanitizer excerpts, fixed code, protection check and explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| At least four bugs correctly identified and classified | 5 |
| Sanitizer reports matched to the bugs | 3 |
| All bugs fixed, clean sanitizer runs | 4 |
| Protections checked and explained, with the closing paragraph | 3 |
