---
title: Reverse a file format
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

Choose an undocumented or poorly documented binary format you can legally work with: a game save file, a device configuration export from your own device, or a format from an old program you own. (If you have none, ask a classmate to write a generator for a mystery format.)

1. Create at least five samples that differ in controlled ways.
2. Hex-dump and diff them; identify magic, version, lengths, fields, endianness, compression and checksums.
3. Write a parser (Python or Kaitai Struct) that reads all samples and verifies checksums.
4. Write a short specification table.
5. Optionally, write a modified file and confirm the original program accepts it.

## What to hand in

A link to the parser and samples, and a text answer with the specification and your method.

## How it's graded

| Criterion | Points |
| --- | --- |
| Controlled samples | 2 |
| Correct field identification | 5 |
| Working parser with checksum verification | 5 |
| Specification | 3 |
