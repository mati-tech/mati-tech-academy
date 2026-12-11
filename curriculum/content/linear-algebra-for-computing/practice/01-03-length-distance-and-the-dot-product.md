---
title: A tiny film recommender
kind: homework
submit: text
points: 15
minutes: 45
---

## Task

Five people rated six films from 1 to 5 (0 means "not seen"):

| Person | Film 1 | Film 2 | Film 3 | Film 4 | Film 5 | Film 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Dina | 5 | 4 | 0 | 1 | 0 | 2 |
| Amir | 4 | 5 | 1 | 0 | 0 | 1 |
| Oleg | 1 | 0 | 5 | 4 | 5 | 0 |
| Lena | 0 | 1 | 4 | 5 | 4 | 1 |
| Timur | 5 | 5 | 0 | 0 | 1 | 0 |

1. **By hand** (show your working): the dot product and the cosine similarity of Dina and Amir. Round to 3 decimals.
2. **In NumPy**: store the table as a 5 × 6 array. Write a function `cosine_similarity(a, b)` and compute Dina's similarity to every other person.
3. Who is most similar to Dina, and who is least similar? Does that match what you see in the table?
4. Compute the plain **dot product** and the **Euclidean distance** between Dina and each other person as well. Which person has the highest dot product with Dina? Is it the same person as the highest cosine similarity? Explain any difference in one or two sentences.
5. Recommend one film Dina hasn't seen (films 3 and 5), based on how her most similar person rated them.

## What to hand in

Your hand working for step 1, your Python code, its output, and short answers to steps 3–5, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct hand calculation of the dot product and cosine similarity | 4 |
| Working NumPy code with a reusable `cosine_similarity` function | 4 |
| Correct most and least similar people, checked against the table | 2 |
| Dot products and distances computed; explains why Timur has the highest dot product (his two 5s make his vector longer, and the dot product grows with length) while Amir has the highest cosine similarity | 3 |
| A sensible recommendation with a reason | 2 |
