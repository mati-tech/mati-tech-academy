---
title: Dynamic memory
module: 5
position: 2
minutes: 35
objectives:
  - Explain the difference between automatic (stack) and allocated (heap) memory
  - Allocate and free memory with malloc, calloc and free, checking for failure
  - Grow a block of memory with realloc safely
  - Follow the ownership rule so that every allocation is freed exactly once
skills: [c-pointers-memory]
sources:
  - title: "cppreference.com: malloc"
    url: https://en.cppreference.com/w/c/memory/malloc
  - title: "cppreference.com: realloc"
    url: https://en.cppreference.com/w/c/memory/realloc
  - title: "cppreference.com: free"
    url: https://en.cppreference.com/w/c/memory/free
  - title: "cppreference.com: Storage duration"
    url: https://en.cppreference.com/w/c/language/storage_duration
---

## Why this matters

So far every array had a size fixed when you wrote the code. But how many lines will a file have? How many products will a user add? Often you only find out while the program runs. Python lists simply grow. In C you ask the system for memory while the program runs, and you give it back when you're done. This is **dynamic memory**, and it's both C's power and the source of its most famous bugs: leaks, double frees and use after free.

## Two kinds of memory

| | Automatic ("the stack") | Allocated ("the heap") |
| --- | --- | --- |
| What uses it | Local variables and parameters | Memory you request with `malloc` and friends |
| Size | Fixed when you write the code | Chosen while the program runs |
| Lifetime | Ends automatically when the function returns | Lasts until **you** call `free` |
| Typical limit | Small (often a few megabytes) | Large (most of the computer's free memory) |

The C standard calls these **automatic** and **allocated** storage. "Stack" and "heap" are the usual names for where they live.

That table explains the dangling pointer from the pointers lesson: a local variable dies with its function. Allocated memory doesn't, so it's the right way to create data that must outlive a function.

## malloc and free

`malloc` (memory allocate), from `<stdlib.h>`, reserves a number of **bytes** and returns a pointer to the first one, or `NULL` if it can't. `free` gives the memory back.

```c
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    size_t count = 5;
    int *squares = malloc(count * sizeof *squares);
    if (squares == NULL) {
        fprintf(stderr, "Out of memory\n");
        return 1;
    }

    for (size_t i = 0; i < count; i++) {
        squares[i] = (int)((i + 1) * (i + 1));
    }
    for (size_t i = 0; i < count; i++) {
        printf("%d ", squares[i]);
    }
    printf("\n");

    free(squares);
    squares = NULL;
    return 0;
}
```

```text
1 4 9 16 25 
```

Step by step:

1. `count * sizeof *squares` is the number of bytes needed: 5 elements times the size of one element. Writing `sizeof *squares` (the size of what `squares` points to) instead of `sizeof(int)` keeps it correct even if you later change the type.
2. **Always check for `NULL`.** If memory runs out, `malloc` returns `NULL`, and using it would crash.
3. Use the memory like an array.
4. `free(squares)` returns it. Setting the pointer to `NULL` afterwards prevents accidental use of freed memory.

`fprintf(stderr, …)` prints to **standard error**, the stream meant for error messages, so they don't mix with normal output.

> [!NOTE]
> `malloc` returns memory with **unknown contents**. `calloc(count, size)` allocates `count` elements of `size` bytes each and sets every byte to zero: `int *counts = calloc(26, sizeof *counts);` gives 26 integers that all start at 0.

## The three classic mistakes

1. **Memory leak:** forgetting to `free`. The memory stays reserved until the program ends. In a long-running program, such as a server, leaks build up until memory runs out.
2. **Double free:** calling `free` twice on the same pointer. This is undefined behaviour and can corrupt the memory system.
3. **Use after free:** reading or writing memory after freeing it. Also undefined behaviour, and a common source of security vulnerabilities.

The rule that prevents all three is **ownership**: for every allocation, decide which part of the code owns it and is responsible for freeing it, exactly once. A common pattern is a pair of functions: one creates the thing, one destroys it.

## Growing memory with realloc

`realloc(ptr, new_size)` changes the size of an allocated block. It may move the data to a new place, copying it, and returns the new address, or `NULL` on failure, in which case **the old block is still valid**. So never write `p = realloc(p, …)` directly: on failure you'd lose your only pointer to the old memory, which leaks it. Use a temporary pointer:

```c
int *bigger = realloc(numbers, new_capacity * sizeof *numbers);
if (bigger == NULL) {
    /* numbers is still valid: free it or keep using it */
} else {
    numbers = bigger;
}
```

## Example: a list that grows

This program reads whole numbers, one per line, until input ends, storing them all however many there are. When the array is full it doubles its capacity, a strategy that keeps the number of `realloc` calls small.

```c
#include <stdio.h>
#include <stdlib.h>

typedef struct {
    long *items;
    size_t count;
    size_t capacity;
} LongList;

int list_push(LongList *list, long value) {
    if (list->count == list->capacity) {
        size_t new_capacity = list->capacity == 0 ? 4 : list->capacity * 2;
        long *bigger = realloc(list->items, new_capacity * sizeof *bigger);
        if (bigger == NULL) {
            return 0;                    /* failure: the list is unchanged */
        }
        list->items = bigger;
        list->capacity = new_capacity;
    }
    list->items[list->count] = value;
    list->count++;
    return 1;
}

void list_free(LongList *list) {
    free(list->items);
    list->items = NULL;
    list->count = 0;
    list->capacity = 0;
}

int main(void) {
    LongList list = {NULL, 0, 0};
    char line[64];

    while (fgets(line, sizeof line, stdin) != NULL) {
        char *end;
        long value = strtol(line, &end, 10);
        if (end == line) {
            continue;                    /* skip lines without a number */
        }
        if (!list_push(&list, value)) {
            fprintf(stderr, "Out of memory\n");
            list_free(&list);
            return 1;
        }
    }

    long total = 0;
    for (size_t i = 0; i < list.count; i++) {
        total += list.items[i];
    }
    printf("Read %zu numbers (capacity %zu), total %ld\n", list.count, list.capacity, total);
    list_free(&list);
    return 0;
}
```

If the input is the numbers 1 to 10, one per line, it prints:

```text
Read 10 numbers (capacity 16), total 55
```

The capacity grew 4 → 8 → 16. Things to notice:

- `realloc(NULL, size)` behaves like `malloc`, so the very first push works with `items` starting as `NULL`.
- `list_push` reports failure instead of crashing, and the caller decides what to do.
- `list_free` is the "destroy" half of the ownership pair; `main` owns the list and calls it on every path out of the program.

To try it, type numbers and finish with Ctrl+D (Linux, macOS, WSL), or send a file into it: `./numbers < data.txt`.

## Returning allocated data from a function

Here's the correct version of the "return something created inside a function" idea, using allocated memory. The **caller** owns the result and must free it:

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Returns a new string "<first> <last>". The caller must free it. Returns NULL if out of memory. */
char *make_full_name(const char *first, const char *last) {
    size_t size = strlen(first) + 1 + strlen(last) + 1;   /* space and '\0' */
    char *full = malloc(size);
    if (full == NULL) {
        return NULL;
    }
    snprintf(full, size, "%s %s", first, last);
    return full;
}

int main(void) {
    char *name = make_full_name("Ada", "Lovelace");
    if (name == NULL) {
        return 1;
    }
    printf("%s (%zu characters)\n", name, strlen(name));
    free(name);
    return 0;
}
```

```text
Ada Lovelace (12 characters)
```

Write down who frees what in a comment next to any function that returns allocated memory, as above. It's the most useful documentation in C code.

## Try it

1. Change the squares example to ask for `count` at run time (with safe input) instead of fixing it at 5.
2. Add `long list_max(const LongList *list)` to the growing-list program. What should it do when the list is empty?
3. Write `char *repeat(const char *s, int times)` that returns a new string with `s` repeated `times` times, and free the result in `main`.
4. Which line has the bug?

```c
char *p = malloc(10);
free(p);
p[0] = 'x';
```

(The last one: it writes to memory after it was freed. In the next lesson, AddressSanitizer reports exactly this as "heap-use-after-free".)

## Summary

- Local variables live in automatic memory and die with their function; `malloc`, `calloc` and `realloc` give allocated memory that lives until `free`.
- Allocate with `malloc(count * sizeof *p)` and always check for `NULL`.
- Free every allocation exactly once; set pointers to `NULL` after freeing.
- Grow with `realloc` through a temporary pointer, because on failure the old block is still valid.
- Decide who owns each allocation; pair create and destroy functions, and document who frees returned memory.

## Key terms

- **Dynamic memory:** Memory requested while the program runs, rather than fixed in the code.
- **Heap:** The common name for the area where allocated memory comes from.
- **Stack:** The common name for the area that holds local variables.
- **malloc / free:** Functions that allocate a block of memory and give it back.
- **realloc:** A function that resizes an allocated block, possibly moving it.
- **Memory leak:** Allocated memory that is never freed.
- **Use after free:** Accessing memory after it has been freed; undefined behaviour.
- **Ownership:** Responsibility for freeing a particular allocation.
