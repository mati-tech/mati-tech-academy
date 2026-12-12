---
title: Jobs, CronJobs and DaemonSets
module: 3
position: 3
minutes: 25
objectives:
  - Run one-off tasks to completion with Jobs
  - Schedule recurring tasks with CronJobs
  - Run one Pod per node with DaemonSets
  - Choose the right workload type for each task
skills: [kubernetes-workloads]
sources:
  - title: "Kubernetes documentation: Jobs"
    url: https://kubernetes.io/docs/concepts/workloads/controllers/job/
  - title: "Kubernetes documentation: CronJob"
    url: https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/
  - title: "Kubernetes documentation: DaemonSet"
    url: https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/
---

## Why this matters

Not everything is a web server. Database migrations, nightly reports, cleaning old files, sending reminder emails, and agents that collect logs from every machine all need different behaviour: run once and finish, run on a schedule, or run everywhere. Kubernetes has a workload type for each.

## Jobs

A **Job** runs Pods until a number of them **complete successfully**, retrying failures:

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: migrate-2026-03
spec:
  backoffLimit: 3                  # retries before the Job is marked failed
  activeDeadlineSeconds: 600       # give up after 10 minutes
  ttlSecondsAfterFinished: 86400   # clean up the Job a day later
  template:
    spec:
      restartPolicy: Never         # Jobs use Never or OnFailure
      containers:
        - name: migrate
          image: ghcr.io/mati-tech/shop-api:1.4.0
          command: ["python", "-m", "shop.migrate"]
          envFrom: [{ secretRef: { name: api-secrets } }]
```

```bash
kubectl apply -f job.yaml
kubectl get jobs
kubectl logs job/migrate-2026-03
kubectl wait --for=condition=complete job/migrate-2026-03 --timeout=10m
```

For parallel work, set `completions` and `parallelism` (for example process 100 files with 10 Pods at a time), or `completionMode: Indexed` so each Pod gets an index.

Tasks must be **idempotent**: a retry or a duplicate Pod must not cause damage (a migration tool that records applied migrations, an email job that marks messages as sent).

## CronJobs

A **CronJob** creates Jobs on a schedule:

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: nightly-report
spec:
  schedule: "30 2 * * *"           # 02:30 every day
  timeZone: "Asia/Kabul"
  concurrencyPolicy: Forbid        # don't start if the previous run is still going
  startingDeadlineSeconds: 600
  successfulJobsHistoryLimit: 3
  failedJobsHistoryLimit: 3
  jobTemplate:
    spec:
      backoffLimit: 2
      template:
        spec:
          restartPolicy: OnFailure
          containers:
            - name: report
              image: ghcr.io/mati-tech/reports:2.1.0
              args: ["--since", "24h"]
```

Test a CronJob immediately with `kubectl create job --from=cronjob/nightly-report test-run`. Monitor that it **ran and succeeded** (an alert on failed Jobs, or a "heartbeat" check-in from the job), because a silently failing nightly job is easy to miss.

## DaemonSets

A **DaemonSet** runs one Pod on every node (or on selected nodes), including nodes added later. Typical uses: log collectors (Fluent Bit), metrics agents (node-exporter), network plugins and storage drivers.

```yaml
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: node-exporter
  namespace: monitoring
spec:
  selector: { matchLabels: { app: node-exporter } }
  template:
    metadata: { labels: { app: node-exporter } }
    spec:
      tolerations:
        - operator: Exists           # run on control-plane and tainted nodes too
      containers:
        - name: node-exporter
          image: quay.io/prometheus/node-exporter:v1.8.2
          ports: [{ containerPort: 9100 }]
```

## Choosing a workload type

| Need | Use |
| --- | --- |
| Long-running, interchangeable replicas (web, API) | Deployment |
| Stable identity and own storage per replica (databases, Kafka) | StatefulSet |
| Run to completion once (migration, import) | Job |
| Run to completion on a schedule (reports, cleanup) | CronJob |
| One per node (agents) | DaemonSet |

## Common mistakes

- **Jobs that aren't idempotent**, causing double charges or duplicate emails on retry.
- **CronJobs piling up** because `concurrencyPolicy` allows overlapping runs.
- **Never cleaning up finished Jobs** (`ttlSecondsAfterFinished`, history limits).
- **No alert when a scheduled job fails.**

## Try it

1. A data import must process 50 files, at most 5 at a time. Which settings do you use?
2. Your nightly backup CronJob sometimes takes 26 hours. What problem does that cause and how do you prevent it?

Possible answers: 1. A Job with `completions: 50`, `parallelism: 5` and `completionMode: Indexed` so each Pod picks file number `JOB_COMPLETION_INDEX`. 2. Runs overlap, competing for resources and possibly corrupting output; set `concurrencyPolicy: Forbid` (or `Replace`), add `activeDeadlineSeconds`, alert on long runs, and fix the root cause (incremental backups).

## Summary

- Jobs run Pods to completion with retries and deadlines; make tasks idempotent.
- CronJobs schedule Jobs with time zones, concurrency policy and history limits; test with `create job --from` and monitor failures.
- DaemonSets run one Pod per node for agents.
- Pick the workload type by behaviour: long-running, stateful, once, scheduled or per-node.

## Key terms

- **Job:** A controller that runs Pods until they complete successfully.
- **CronJob:** Creates Jobs on a schedule.
- **DaemonSet:** Runs a Pod on every (selected) node.
- **backoffLimit:** How many times a Job retries.
- **concurrencyPolicy:** Whether CronJob runs may overlap.
