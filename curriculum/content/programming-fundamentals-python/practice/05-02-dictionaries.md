---
title: Word frequency counter
kind: homework
submit: [text, file]
points: 15
minutes: 45
---

## Task

Write `words.py` that analyses a piece of text:

1. Ask the user to paste a sentence or paragraph.
2. Make it lowercase and remove the punctuation characters `. , ! ? ; :` (Hint: loop over them and use `text.replace(mark, "")`.)
3. Split it into words and count each word with a dictionary.
4. Print:
   - the total number of words;
   - the number of **different** words;
   - the 3 most common words with their counts, most common first;
   - every word that appears exactly once, in alphabetical order.

Write at least two functions, for example `clean(text)` and `count_words(words)`, and test `count_words` with at least two asserts.

Example (your exact output format may differ):

```text
Paste some text: The cat sat. The cat ran! A dog sat.
Words: 9
Different words: 6
Most common: the (2), cat (2), sat (2)
Used once: a, dog, ran
```

## What to hand in

Your `words.py` and the output for a paragraph of at least 40 words of your choice.

## How it's graded

| Criterion | Points |
| --- | --- |
| Text cleaned and split correctly | 3 |
| Words counted with a dictionary | 4 |
| Totals, top 3 and single-use words correct | 5 |
| At least two functions, with asserts for count_words | 3 |

## Hints

To get the top 3, you can sort the dictionary's items by count: `sorted(counts.items(), key=lambda pair: pair[1], reverse=True)[:3]`. A `lambda` is a tiny unnamed function; here it says "sort by the second element of each pair, the count".
