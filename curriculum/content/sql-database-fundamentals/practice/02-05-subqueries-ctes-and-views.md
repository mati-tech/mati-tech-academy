---
title: Answer the bookshop manager's questions
kind: homework
submit: text
points: 20
minutes: 60
---

## Task

The bookshop manager sends you eight questions. Answer each with **one** SQL query on the bookshop database (reset it first with `\i bookshop.sql`). "Sales" always means orders that weren't cancelled, and revenue is quantity × unit price.

1. Revenue per genre, highest first. (Check: Literary is top with 57.00.)
2. Copies sold per author's country, highest first.
3. The number of orders per customer city, including cancelled ones. Leave out customers with no orders.
4. Books with fewer than 3 copies in stock that have been ordered at least once, so the manager can restock them. Use `EXISTS` or `IN`.
5. The customer who ordered most recently, and the date.
6. For each customer: name, number of sales orders, and total spent, including customers with no sales (show 0, not NULL). Sort by total spent, highest first.
7. Each book's share of total revenue as a percentage with one decimal, using a CTE for the total.
8. Create a view `low_stock` showing title, author name and stock for books with 3 or fewer copies, then query it sorted by stock.

## What to hand in

For each question: your query and its result. For question 6, add one sentence explaining how you made customers without sales appear with 0.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct results for questions 1–5 (2 points each) | 10 |
| Question 6 correct, with LEFT JOIN and COALESCE explained | 4 |
| Question 7 correct, using a CTE | 3 |
| Question 8 view created and queried | 3 |
