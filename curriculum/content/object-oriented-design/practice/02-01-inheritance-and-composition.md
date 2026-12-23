---
title: From inheritance to composition
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Start from this design: `Report` with subclasses `PdfEmailReport`, `PdfTelegramReport`, `HtmlEmailReport`, `HtmlTelegramReport`, `CsvEmailReport`, each duplicating formatting and delivery code.

1. Implement (or sketch in code) the inheritance version and count classes and duplicated code.
2. Refactor to composition with `Formatter` and `Delivery` abstractions and a `Report` that holds one of each.
3. Add a new format (Markdown) and a new delivery (S3 upload) and count what changed.
4. Draw UML class diagrams of both designs.
5. Write tests using fake deliveries.

## What to hand in

A link to the code and a text answer with the diagrams and change counts.

## How it's graded

| Criterion | Points |
| --- | --- |
| Inheritance analysis | 3 |
| Correct composition design | 5 |
| Extension with change count | 3 |
| UML diagrams | 2 |
| Tests with fakes | 2 |
