---
title: Process a day at the bookshop safely
kind: lab
submit: text
points: 15
minutes: 45
---

## Task

Reset the bookshop (`\i bookshop.sql`). Process today's events **in order**, using a transaction for every event that needs more than one change. For each `UPDATE` or `DELETE`, run the matching `SELECT` first.

1. **Delivery:** 5 more copies of Anna Karenina and 3 more of The Brothers Karamazov arrive.
2. **New customer and order:** Daniyar Seitkali (daniyar@example.com, Astana) signs up and orders 1 Emma and 2 Frankenstein at their current prices. Create the customer, the order and its items, and reduce the stock, all in one transaction.
3. **Cancellation:** Tom Fischer cancels his `new` order (order 7). Set its status to `cancelled` and put its books back in stock, in one transaction.
4. **Failed order:** Lina Haddad tries to order 3 copies of Crime and Punishment, but there are only 2. Run the whole order as one transaction, show the error, and show that no order or item was left behind.
5. **Price change:** All Romance books go up by 0.50. Check how many rows changed.

Finally, write **one** query that proves the stock of every book is correct after the day: show each title with its stock.

## What to hand in

Your statements and psql's replies for every event, the error from event 4 with the proof that nothing was left behind, and the final stock query and result. Explain in one sentence why event 3 must be a single transaction.

## How it's graded

| Criterion | Points |
| --- | --- |
| Events 1 and 5 correct, with SELECT checks and row counts | 3 |
| Event 2 in one transaction with all four changes correct | 4 |
| Event 3 in one transaction, with stock restored correctly | 3 |
| Event 4 fails cleanly and nothing is left behind | 3 |
| Final stock correct, with the explanation | 2 |
