---
title: Keep data safe
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

1. Create a Secret with a database password (from the command line, not a committed file) and a StatefulSet running PostgreSQL 17 with a headless Service and a `volumeClaimTemplate` of 1 GiB.
2. Create a table and insert rows (`kubectl exec` with `psql`). Delete the Pod and show the data is still there after it's recreated.
3. Show the PVC and PV and explain their reclaim policy. What would happen if you deleted the PVC?
4. Write a CronJob that runs `pg_dump` every night into a second PVC (or to object storage if you have it), with `concurrencyPolicy: Forbid`. Trigger it once manually and show the dump file.
5. Restore the dump into a new database and verify the rows.
6. Write a short paragraph: would you run this database in Kubernetes in production? Why or why not?

## What to hand in

A link to your manifests (without secret values) and a text answer with the outputs of steps 2–5 and your paragraph for step 6.

## How it's graded

| Criterion | Points |
| --- | --- |
| StatefulSet with headless Service, Secret and volume claim | 6 |
| Data survives Pod deletion | 3 |
| PVC/PV and reclaim policy explained | 3 |
| Backup CronJob working | 4 |
| Restore verified and reasoned production decision | 4 |
