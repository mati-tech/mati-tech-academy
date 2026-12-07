---
title: A dynamic contact list
kind: homework
submit: [file, text]
points: 20
minutes: 75
---

## Task

Build a contact list that can hold any number of contacts.

1. Define:

   ```c
   typedef struct {
       char *name;      /* allocated with malloc */
       char phone[20];
   } Contact;

   typedef struct {
       Contact *items;
       size_t count;
       size_t capacity;
   } ContactList;
   ```

2. Write these functions in `contacts.c`, with prototypes in `contacts.h`:
   - `int contacts_add(ContactList *list, const char *name, const char *phone)`: copies the name into newly allocated memory of exactly the right size, grows the array with `realloc` when it's full, and returns 1 on success or 0 on failure without losing existing contacts.
   - `const Contact *contacts_find(const ContactList *list, const char *name)`: returns a pointer to the matching contact, or `NULL`.
   - `int contacts_remove(ContactList *list, const char *name)`: frees that contact's name and moves the later contacts down one place.
   - `void contacts_free(ContactList *list)`: frees every name and the array.
3. Write `main.c` that adds at least five contacts, finds one that exists and one that doesn't, removes one, and prints the list before and after.
4. Build with a Makefile and check your program with **both** tools:
   - `gcc -std=c17 -Wall -Wextra -pedantic -g -fsanitize=address …` and run it;
   - a normal `-g` build run under `valgrind --leak-check=full ./contacts`.

## What to hand in

- All source files and the Makefile.
- The last lines of the Valgrind output, showing "All heap blocks were freed -- no leaks are possible" and "ERROR SUMMARY: 0 errors".

## How it's graded

| Criterion | Points |
| --- | --- |
| contacts_add copies the name and grows safely with realloc | 6 |
| contacts_find and contacts_remove correct; remove frees the name | 5 |
| contacts_free frees everything | 3 |
| Runs clean under AddressSanitizer and Valgrind (output shown) | 4 |
| Header, Makefile, no warnings | 2 |

## Hints

Valgrind runs on Linux, including WSL. If you work on a Mac without a Linux environment, hand in the AddressSanitizer run and say so in your submission. Don't combine `-fsanitize=address` and Valgrind in the same build: use two separate builds.
