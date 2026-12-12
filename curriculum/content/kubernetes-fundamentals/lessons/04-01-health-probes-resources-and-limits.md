---
title: Health probes, resources and limits
module: 4
position: 1
minutes: 35
objectives:
  - Configure startup, readiness and liveness probes correctly
  - Set CPU and memory requests and limits from measurements
  - Explain QoS classes, throttling and OOM kills
  - Avoid probe and resource settings that cause outages
skills: [kubernetes-workloads]
sources:
  - title: "Kubernetes documentation: Configure liveness, readiness and startup probes"
    url: https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/
  - title: "Kubernetes documentation: Resource management for Pods and containers"
    url: https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/
  - title: "Kubernetes documentation: Pod Quality of Service classes"
    url: https://kubernetes.io/docs/concepts/workloads/pods/pod-qos/
---

## Why this matters

Kubernetes can only keep your app healthy if it knows **when the app is healthy** and **how much it needs**. Probes tell it when to send traffic and when to restart; requests and limits tell the scheduler where Pods fit and protect neighbours from greedy containers. Wrong settings are among the most common causes of outages in Kubernetes.

## Three probes

| Probe | Question | On failure |
| --- | --- | --- |
| **startupProbe** | Has the app finished starting? | Keep waiting (other probes are paused); restart if it never starts |
| **readinessProbe** | Can it serve traffic right now? | Remove from Service endpoints (no restart) |
| **livenessProbe** | Is it stuck beyond recovery? | Restart the container |

```yaml
containers:
  - name: api
    image: ghcr.io/mati-tech/shop-api:1.4.0
    ports: [{ name: http, containerPort: 8000 }]
    startupProbe:
      httpGet: { path: /healthz, port: http }
      periodSeconds: 5
      failureThreshold: 24             # up to 2 minutes to start
    readinessProbe:
      httpGet: { path: /ready, port: http }
      periodSeconds: 5
      failureThreshold: 3
    livenessProbe:
      httpGet: { path: /healthz, port: http }
      periodSeconds: 10
      failureThreshold: 3
      timeoutSeconds: 2
```

Probe types: `httpGet` (2xx/3xx is success), `tcpSocket`, `exec` (command exit code 0), `grpc`.

Design the endpoints carefully:

- `/ready` can check that the app's own dependencies needed to serve (database connection pool) are available, so a Pod that lost its database stops receiving traffic.
- `/healthz` (liveness) should check only that **this process** works (it can respond, it isn't deadlocked). **Never** check the database in liveness: if the database has a hiccup, every Pod restarts at once and the outage gets worse.
- Keep probes cheap and fast.
- Use a startup probe for slow starters instead of a long `initialDelaySeconds` on liveness.

## Requests and limits

```yaml
    resources:
      requests:
        cpu: 250m            # 0.25 CPU core
        memory: 256Mi
      limits:
        memory: 512Mi        # no CPU limit (see below)
```

- **Requests** are what the scheduler reserves: a Pod is only placed on a node with that much unrequested capacity. They also decide each container's share of CPU under contention.
- **Limits** are hard caps:
  - **Memory over the limit → the container is OOM-killed** (exit code 137).
  - **CPU over the limit → throttled** (slowed down), never killed. Throttling can cause high latency even when the node has idle CPU, so many teams set **CPU requests but no CPU limits** for latency-sensitive services, and memory limits always.

Units: CPU in cores or millicores (`500m` = half a core); memory in `Mi`/`Gi` (powers of two).

## QoS classes

Kubernetes derives a **Quality of Service class** used when a node runs out of memory:

- **Guaranteed:** requests = limits for CPU and memory in every container. Evicted last.
- **Burstable:** some requests set. Most Pods.
- **BestEffort:** no requests or limits. Evicted first.

Important services should be Guaranteed or at least Burstable with realistic memory requests.

## Finding the right numbers

Measure, don't guess:

```bash
kubectl top pods                     # needs metrics-server
kubectl top pods --containers
kubectl describe node lab-worker     # "Allocated resources": requests vs capacity
```

Start with requests near typical usage and memory limits with headroom above peak (for example 1.5–2×), then adjust from monitoring (Prometheus, module 5). The **Vertical Pod Autoscaler** in recommendation mode suggests values. Language runtimes need care: set the JVM heap or Node.js `--max-old-space-size` below the container limit.

## Common mistakes

- **Liveness probes that check the database**, causing restart storms.
- **No requests**, so the scheduler packs Pods onto nodes until they fall over.
- **Memory limit below real peak usage**, causing repeated OOM kills.
- **Tight CPU limits** on latency-sensitive apps, causing throttling.
- **Same endpoint and aggressive thresholds for liveness and readiness**, restarting Pods that are only briefly busy.

## Try it

1. Your Java service takes 90 seconds to start; with a liveness probe starting after 30 seconds, it restarts forever. Fix it.
2. A Pod's memory usage is usually 300 MiB, with peaks of 450 MiB. Suggest requests and limits.

Possible answers: 1. Add a startup probe on the health endpoint with `periodSeconds: 10` and `failureThreshold: 15` (up to 150 seconds); liveness and readiness start only after it succeeds. 2. For example memory request 350Mi and limit 700Mi (headroom above the peak), CPU request from measured usage (for example 200m) and no CPU limit; review after watching real usage.

## Summary

- Startup probes protect slow starts, readiness controls traffic, liveness restarts stuck processes; liveness must not depend on other services.
- Requests drive scheduling and fair CPU sharing; memory limits kill, CPU limits throttle.
- QoS classes decide eviction order; measure usage with `kubectl top` and monitoring to set values.

## Key terms

- **Readiness / liveness / startup probe:** Checks for serving traffic / being alive / having started.
- **Request:** The resources reserved for a container when scheduling.
- **Limit:** The maximum a container may use.
- **OOMKilled:** Killed for exceeding the memory limit.
- **CPU throttling:** Slowing a container that reaches its CPU limit.
- **QoS class:** Guaranteed, Burstable or BestEffort, based on requests and limits.
