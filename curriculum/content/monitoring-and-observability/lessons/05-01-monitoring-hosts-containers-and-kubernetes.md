---
title: Monitoring hosts, containers and Kubernetes
module: 5
position: 1
minutes: 30
objectives:
  - Monitor Linux and Windows hosts with exporters and the USE method
  - Monitor containers with cAdvisor and Kubernetes with kube-state-metrics
  - Monitor databases, queues and network devices with exporters
  - Use the kube-prometheus-stack for a ready-made setup
skills: [metrics-monitoring]
sources:
  - title: "Prometheus: node_exporter"
    url: https://github.com/prometheus/node_exporter
  - title: "kube-prometheus-stack Helm chart"
    url: https://github.com/prometheus-community/helm-charts/tree/main/charts/kube-prometheus-stack
  - title: "Prometheus documentation: Exporters and integrations"
    url: https://prometheus.io/docs/instrumenting/exporters/
---

## Why this matters

When the service dashboard says "users are affected", the next question is "which resource is the bottleneck?". Infrastructure metrics answer it: a full disk, memory pressure, a saturated database connection pool, a network link at capacity. Most of these come from ready-made exporters, so you rarely write anything yourself.

## Hosts

- **node_exporter** (Linux): CPU, memory, disks, filesystems, network, load, pressure stall information.
- **windows_exporter**: the same for Windows, plus services and IIS.

Useful queries (USE method):

```promql
# CPU utilisation per host
100 * (1 - avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])))

# memory: available percentage
100 * node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes

# saturation: CPU pressure (share of time tasks waited for CPU)
rate(node_pressure_cpu_waiting_seconds_total[5m])

# filesystem filling up in 4 hours
predict_linear(node_filesystem_avail_bytes{fstype!~"tmpfs|overlay"}[1h], 4 * 3600) < 0

# network errors
rate(node_network_receive_errs_total[5m]) > 0
```

## Containers and Kubernetes

- **cAdvisor** (built into the kubelet) gives per-container CPU, memory, throttling, network and filesystem metrics: `container_cpu_usage_seconds_total`, `container_memory_working_set_bytes`, `container_cpu_cfs_throttled_periods_total`.
- **kube-state-metrics** turns Kubernetes object state into metrics: desired vs available replicas, Pod phases and restarts, Job status, HPA targets, PVC status.
- **metrics-server** provides `kubectl top` and HPA data (not for long-term monitoring).

```promql
# memory use vs limit, per container
container_memory_working_set_bytes{container!=""} / on (namespace, pod, container) kube_pod_container_resource_limits{resource="memory"}

# Deployments with fewer available replicas than desired
kube_deployment_spec_replicas != kube_deployment_status_replicas_available

# Pods restarting often
increase(kube_pod_container_status_restarts_total[1h]) > 3

# CPU throttling ratio
rate(container_cpu_cfs_throttled_periods_total[5m]) / rate(container_cpu_cfs_periods_total[5m])
```

The **kube-prometheus-stack** Helm chart installs Prometheus (via the Prometheus Operator), Alertmanager, Grafana, node-exporter and kube-state-metrics with dashboards and alert rules from the community "kubernetes-mixin". In Kubernetes, you tell Prometheus what to scrape with **ServiceMonitor** and **PodMonitor** objects:

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: checkout
  namespace: shop
  labels: { release: monitoring }        # must match the Prometheus selector
spec:
  selector:
    matchLabels: { app: checkout }
  endpoints:
    - port: http
      path: /metrics
      interval: 30s
```

## Databases, queues and the rest

There is an exporter for almost everything: `postgres_exporter`, `mysqld_exporter`, `redis_exporter`, `mongodb_exporter`, RabbitMQ and Kafka exporters, `blackbox_exporter` (HTTP/TCP/ICMP probes, next lesson), `snmp_exporter` for routers, switches, UPS units and printers, and cloud exporters (CloudWatch, Azure Monitor). Key database signals: connections vs maximum, query latency, slow queries, replication lag, locks, cache hit ratio, disk usage. For queues: depth, age of oldest message, consumer count, publish/consume rates.

## Common mistakes

- **Alerting on high CPU** instead of user impact and saturation.
- **Ignoring disk and inode usage** until a full disk takes the database down.
- **Monitoring the database host but not the database** (connections, replication lag).
- **Not monitoring the monitoring system** (Prometheus itself, Alertmanager delivery).

## Try it

1. Write a query that shows each container's memory use as a percentage of its limit.
2. Which three metrics would you watch first on a PostgreSQL server that "feels slow"?

Possible answers: 1. `100 * container_memory_working_set_bytes{container!=""} / on (namespace, pod, container) kube_pod_container_resource_limits{resource="memory"}`. 2. For example: active connections vs `max_connections` (pool saturation), query latency/slow queries (`pg_stat_statements` via the exporter), and disk I/O latency or CPU on the host; also replication lag and locks if relevant.

## Summary

- node_exporter and windows_exporter give host USE metrics; predict disk exhaustion.
- cAdvisor and kube-state-metrics cover containers and Kubernetes objects; kube-prometheus-stack packages it all with ServiceMonitors.
- Exporters exist for databases, queues, network devices and clouds; monitor the monitoring too.

## Key terms

- **Exporter:** A program translating a system's metrics into Prometheus format.
- **node_exporter:** The standard Linux host exporter.
- **cAdvisor:** Container resource metrics, built into the kubelet.
- **kube-state-metrics:** Metrics about the state of Kubernetes objects.
- **ServiceMonitor:** A Prometheus Operator object describing what to scrape.
