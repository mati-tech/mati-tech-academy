---
title: Observability and troubleshooting
module: 5
position: 3
minutes: 35
objectives:
  - Follow a systematic path to debug Pods, Services and nodes
  - Read events, logs and conditions efficiently
  - Collect metrics with Prometheus and logs centrally
  - Recognise the most common failure patterns and their fixes
skills: [kubernetes-operations-security]
sources:
  - title: "Kubernetes documentation: Troubleshooting applications"
    url: https://kubernetes.io/docs/tasks/debug/debug-application/
  - title: "Kubernetes documentation: Troubleshooting clusters"
    url: https://kubernetes.io/docs/tasks/debug/debug-cluster/
  - title: "Prometheus documentation: Overview"
    url: https://prometheus.io/docs/introduction/overview/
---

## Why this matters

Kubernetes has many moving parts, so "the site is down" can have dozens of causes. Engineers who fix problems quickly don't know every answer; they follow the same path every time from symptom to cause, and they have metrics and logs ready before the incident.

## The debugging path

Work from the outside in, or follow the request:

```text
User ─► DNS ─► load balancer ─► Ingress/Gateway ─► Service ─► EndpointSlice ─► Pod ─► container ─► dependencies
```

1. **What changed?** A deployment, config change, node upgrade? (`kubectl rollout history`, Git log, events.)
2. **Are the Pods running and ready?** `kubectl get pods -n shop -o wide`
3. **Why not?** `kubectl describe pod <pod>` (events, state, last exit code), `kubectl logs <pod> [--previous] [-c container]`
4. **Does the Service have endpoints?** `kubectl get endpointslices -n shop -l kubernetes.io/service-name=api`
5. **Can you reach it from inside?** `kubectl run tmp --rm -it -n shop --image=busybox:1.37 -- wget -qO- http://api:8000/healthz`
6. **Is the Ingress/Gateway routing correctly?** `kubectl describe ingress`, controller logs.
7. **Nodes healthy?** `kubectl get nodes`, `kubectl describe node` (conditions: MemoryPressure, DiskPressure, NotReady), `kubectl top nodes`.

```bash
kubectl get events -n shop --sort-by=.lastTimestamp | tail -20
kubectl get pods -A --field-selector=status.phase!=Running
kubectl logs -l app=api -n shop --tail=50 --prefix           # logs from all Pods with a label
kubectl debug node/lab-worker -it --image=busybox:1.37       # shell on a node (host filesystem at /host)
```

## Common failure patterns

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| `Pending`: "Insufficient cpu/memory" | Requests too big or cluster full | Lower requests, add nodes, check quotas |
| `Pending`: "didn't match node affinity/selector", "untolerated taint" | Placement rules | Fix selectors/tolerations |
| `Pending`: "unbound PersistentVolumeClaims" | No StorageClass or wrong access mode/zone | Check PVC, StorageClass |
| `ImagePullBackOff` | Name/tag/credentials | Fix image or `imagePullSecrets` |
| `CrashLoopBackOff` | App exits: config missing, can't reach DB, bad command | `logs --previous`, check env and Secrets |
| `OOMKilled` | Memory limit too low or leak | Measure, adjust limit, fix leak |
| Running but 0/1 ready | Readiness failing | Probe path/port, app dependencies |
| 502/503 from Ingress | No ready endpoints, wrong service port | Endpoints, `targetPort`, readiness |
| Works, then slow at peak | CPU throttling, too few replicas | Remove CPU limits, HPA |
| Node `NotReady` | kubelet, network, disk full | `describe node`, node logs, replace node |

## Metrics

**Prometheus** is the standard for Kubernetes metrics: it scrapes metrics from applications and components, stores time series, evaluates **alert rules**, and **Grafana** shows dashboards. The **kube-prometheus-stack** Helm chart installs Prometheus, Alertmanager, Grafana, node-exporter and kube-state-metrics with useful default dashboards and alerts.

Useful signals:

- Per service: request rate, error rate, latency (the "RED" method); expose them from your app with a Prometheus client library.
- Per Pod: restarts, CPU (and throttling), memory vs limit, readiness.
- Per node: CPU, memory, disk, network, NotReady.
- Cluster: Pending Pods, failed Jobs, PVC usage, certificate expiry, API server errors.

Alert on **symptoms users feel** (error rate, latency) and on things that will become problems (disk filling, certificates expiring), not on every Pod restart.

## Logs

Applications should log to **stdout/stderr** (ideally structured JSON); the container runtime stores them on the node and `kubectl logs` reads them, but they're lost when Pods or nodes go. Collect them centrally with a DaemonSet agent (Fluent Bit, Vector, Grafana Alloy, the cloud's agent) into Loki, Elasticsearch/OpenSearch or a cloud logging service, with labels for namespace, app and Pod.

**Traces** (OpenTelemetry) show a request's path across services and are the third pillar for debugging distributed systems.

## Common mistakes

- **Restarting or deleting Pods before reading `describe` and logs.**
- **Debugging in the wrong namespace or context.**
- **No central logs**, so evidence disappears with the Pod.
- **Alerts on everything**, so real alerts get ignored.

## Try it

1. Users get HTTP 503 from `shop.example.com` after a deployment. Walk through your first five commands.
2. Which three Prometheus alerts would you create first for a new web service?

Possible answers: 1. `kubectl rollout status deploy/web -n shop` and `kubectl get pods -n shop` (are new Pods ready?); `kubectl describe pod <new pod>` and `kubectl logs <new pod>` (why not?); `kubectl get endpointslices -n shop -l kubernetes.io/service-name=web` (any endpoints?); then `kubectl rollout undo` if the new version is broken while you investigate. 2. Error rate above a threshold (for example 5xx > 2% for 5 minutes), high latency (p95 above the target), and Pods not ready / crash looping for the Deployment (or available replicas below desired).

## Summary

- Debug along the request path: change, Pods, describe/logs, endpoints, in-cluster test, ingress, nodes.
- Recognise the common states and their causes: Pending, ImagePullBackOff, CrashLoopBackOff, OOMKilled, not ready, 502/503.
- Prometheus, Alertmanager and Grafana for metrics and alerts; central logs via node agents; traces with OpenTelemetry.

## Key terms

- **Event:** A record of something that happened to an object, shown by `describe` and `get events`.
- **Condition:** A status flag on Pods or nodes (Ready, MemoryPressure).
- **Prometheus:** A metrics collection and alerting system.
- **kube-state-metrics:** Exposes metrics about Kubernetes objects' state.
- **RED method:** Monitoring rate, errors and duration of requests.
- **OpenTelemetry:** A standard for collecting traces, metrics and logs.
