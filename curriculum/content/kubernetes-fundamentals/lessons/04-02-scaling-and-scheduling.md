---
title: Scaling and scheduling
module: 4
position: 2
minutes: 30
objectives:
  - Autoscale Deployments with the HorizontalPodAutoscaler
  - Explain cluster autoscaling and node pools
  - Control placement with node selectors, affinity, taints and tolerations
  - Spread replicas across zones and nodes for availability
skills: [kubernetes-workloads]
sources:
  - title: "Kubernetes documentation: Horizontal Pod Autoscaling"
    url: https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/
  - title: "Kubernetes documentation: Assigning Pods to Nodes"
    url: https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/
  - title: "Kubernetes documentation: Pod Topology Spread Constraints"
    url: https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/
---

## Why this matters

Traffic isn't constant: an exam-results website gets 50 times its normal load for one morning. Autoscaling adds Pods (and nodes) when needed and removes them afterwards, saving money. Scheduling rules make sure replicas aren't all on one machine or in one data centre, so one failure doesn't take the service down.

## HorizontalPodAutoscaler (HPA)

The HPA changes a Deployment's `replicas` to keep a metric near a target:

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: api
  minReplicas: 3
  maxReplicas: 20
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70        # % of the CPU *request*
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300   # wait 5 minutes before removing Pods
```

- Needs **metrics-server** (or Prometheus Adapter for custom metrics) and **CPU requests** on the Pods, because utilisation is measured against requests.
- Roughly: desired = current × (current metric / target). At 140% average with 4 Pods and a 70% target, it scales to 8.
- Scale on what reflects load: CPU for compute-heavy APIs, requests per second or queue length (custom/external metrics) for others. **KEDA** scales on queues, cron schedules and many event sources, even to zero.
- Don't set `replicas` in your Deployment manifest when an HPA manages it (or GitOps will fight the HPA); remove the field.

The **VerticalPodAutoscaler** adjusts requests instead; don't use VPA and HPA on the same CPU metric.

## Cluster autoscaling

More Pods need more nodes. The **Cluster Autoscaler** or **Karpenter** (on AWS and Azure) adds nodes when Pods are `Pending` for lack of capacity and removes underused nodes. Managed clusters organise nodes in **node pools** (groups of identical machines), for example a general pool, a high-memory pool and a GPU pool, and spot/preemptible pools for cheap interruptible work.

## Controlling placement

**nodeSelector**, the simple way:

```yaml
spec:
  nodeSelector:
    node-pool: high-memory
```

**Node affinity**, with required and preferred rules:

```yaml
affinity:
  nodeAffinity:
    requiredDuringSchedulingIgnoredDuringExecution:
      nodeSelectorTerms:
        - matchExpressions:
            - { key: kubernetes.io/arch, operator: In, values: [amd64] }
```

**Taints and tolerations**: a taint repels Pods from a node unless they tolerate it. Use for dedicated nodes (GPU, special licences):

```bash
kubectl taint nodes gpu-node-1 gpu=true:NoSchedule
```

```yaml
tolerations:
  - { key: gpu, operator: Equal, value: "true", effect: NoSchedule }
nodeSelector:
  node-pool: gpu
```

(The toleration allows the Pod there; the selector makes it go there.)

**Pod anti-affinity** keeps replicas apart, and **topology spread constraints** spread them evenly:

```yaml
topologySpreadConstraints:
  - maxSkew: 1
    topologyKey: topology.kubernetes.io/zone     # spread across availability zones
    whenUnsatisfiable: ScheduleAnyway
    labelSelector: { matchLabels: { app: api } }
  - maxSkew: 1
    topologyKey: kubernetes.io/hostname          # and across nodes
    whenUnsatisfiable: ScheduleAnyway
    labelSelector: { matchLabels: { app: api } }
```

With 3 replicas in 3 zones, losing a zone leaves 2 running. Combine with a PodDisruptionBudget (lesson 2.1).

**PriorityClasses** let important Pods preempt less important ones when the cluster is full.

## Common mistakes

- **HPA without CPU requests**: it can't calculate utilisation.
- **`replicas` in Git plus an HPA**, fighting each other.
- **All replicas on one node or zone** by chance.
- **Taints without tolerations** (Pods never schedule) or tolerations without selectors (Pods land anywhere).

## Try it

1. An HPA targets 60% CPU; 5 Pods average 90%. How many Pods will it aim for?
2. Make sure the 3 replicas of `payments` never share a node.

Possible answers: 1. 5 × 90 / 60 = 7.5, rounded up to 8 (within min and max). 2. Pod anti-affinity with `requiredDuringSchedulingIgnoredDuringExecution`, a `labelSelector` for `app: payments` and `topologyKey: kubernetes.io/hostname` (or a topology spread constraint with `whenUnsatisfiable: DoNotSchedule`).

## Summary

- The HPA scales replicas on metrics relative to requests; KEDA adds event-driven scaling; the cluster autoscaler or Karpenter adds nodes.
- nodeSelector and affinity attract Pods to nodes; taints repel them unless tolerated.
- Spread replicas across nodes and zones with anti-affinity or topology spread constraints.

## Key terms

- **HorizontalPodAutoscaler:** Adjusts the number of replicas based on metrics.
- **Cluster autoscaler / Karpenter:** Adds and removes nodes based on demand.
- **Node pool:** A group of identical nodes.
- **Affinity / anti-affinity:** Rules attracting Pods to or away from nodes or other Pods.
- **Taint / toleration:** A node marking that repels Pods / a Pod's permission to ignore it.
- **Topology spread constraint:** A rule for spreading Pods across zones or nodes.
