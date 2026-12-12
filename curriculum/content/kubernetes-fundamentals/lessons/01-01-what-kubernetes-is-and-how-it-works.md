---
title: What Kubernetes is and how it works
module: 1
position: 1
minutes: 30
preview: true
objectives:
  - Explain what problems Kubernetes solves beyond running containers
  - Describe the control plane components and what runs on each node
  - Explain desired state, controllers and reconciliation
  - Decide when Kubernetes is and isn't the right tool
skills: [kubernetes-workloads]
sources:
  - title: "Kubernetes documentation: Overview"
    url: https://kubernetes.io/docs/concepts/overview/
  - title: "Kubernetes documentation: Cluster architecture"
    url: https://kubernetes.io/docs/concepts/architecture/
  - title: "Kubernetes documentation: Controllers"
    url: https://kubernetes.io/docs/concepts/architecture/controller/
---

## Why this matters

Docker runs containers on one machine. A real service needs more: several copies across machines, restarts when they crash, new versions rolled out without downtime, traffic spread across copies, and more copies when load rises. Doing that by hand or with scripts becomes impossible at scale. **Kubernetes** (often "K8s") is the open-source system most organisations use for it, on every major cloud and on their own servers.

## What Kubernetes does

You tell Kubernetes **what you want**, for example "3 copies of `shop-api:1.4`, each with 256 MB of memory, reachable at `api.example.com`", and it makes that true and **keeps** it true:

- **Scheduling:** chooses which machine runs each container.
- **Self-healing:** restarts crashed containers and replaces copies when a machine dies.
- **Rolling updates and rollbacks:** replaces old versions gradually.
- **Service discovery and load balancing:** stable names and addresses for changing sets of containers.
- **Scaling:** manually or automatically by load.
- **Configuration and secrets**, **storage**, **batch jobs**, and a huge ecosystem of add-ons.

## Architecture

```text
              ┌─────────────────── Control plane ───────────────────┐
 kubectl ───► │ kube-apiserver ◄──► etcd (cluster state)             │
              │       ▲                                              │
              │  kube-scheduler   kube-controller-manager            │
              │                   (cloud-controller-manager)         │
              └───────┬─────────────────────────────────────────────┘
                      │
     ┌────────────────┼────────────────┐
     ▼                ▼                ▼
  Node 1           Node 2           Node 3
  kubelet          kubelet          kubelet
  container        container        container
  runtime          runtime          runtime
  kube-proxy       kube-proxy       kube-proxy
  [Pods]           [Pods]           [Pods]
```

**Control plane:**

- **kube-apiserver:** the front door. Everything (kubectl, controllers, nodes) talks to the API.
- **etcd:** a distributed key-value store holding the cluster's state. Back it up.
- **kube-scheduler:** assigns new Pods to nodes based on resources and rules.
- **kube-controller-manager:** runs **controllers** that keep resources in their desired state.
- **cloud-controller-manager:** talks to the cloud for load balancers, disks and nodes.

**Each node** (worker machine):

- **kubelet:** the agent that starts and watches the node's containers.
- **Container runtime:** containerd or CRI-O runs the containers (images built with Docker work unchanged).
- **kube-proxy** (or a CNI plugin like Cilium doing the same job): implements Service networking.

In managed services (EKS, AKS, GKE, DigitalOcean, and others) the provider runs the control plane for you.

## Desired state and reconciliation

Everything in Kubernetes is an **object** (Pod, Deployment, Service…) described in YAML with a `spec` (what you want) and a `status` (what exists). Controllers run a loop: **observe → compare → act**. If a Deployment wants 3 Pods and only 2 exist (a node died), the controller creates one more. You never say "start a container on node 2"; you change the desired state and let the system reconcile.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: shop-api
spec:
  replicas: 3
  selector:
    matchLabels: { app: shop-api }
  template:
    metadata:
      labels: { app: shop-api }
    spec:
      containers:
        - name: api
          image: ghcr.io/mati-tech/shop-api:1.4.0
```

This is the same declarative idea as infrastructure as code: the YAML lives in Git and is applied by tools.

## When not to use Kubernetes

Kubernetes is powerful but complex. For one small app, a single server with Docker Compose, or a platform service (Render, Cloud Run, Azure Container Apps, App Runner) is often simpler and cheaper. Kubernetes pays off with many services, teams that need a common platform, demanding availability or scaling needs, or portability across clouds and on-premises.

## Common mistakes

- **Thinking Kubernetes replaces Docker images.** It runs the same OCI images.
- **Treating Pods like pets** (fixing them by hand) instead of changing the desired state.
- **Choosing Kubernetes for a tiny app** because it's popular.
- **Forgetting etcd backups** on self-managed clusters.

## Try it

1. A node with 4 Pods of a Deployment (replicas: 6) loses power. Describe what happens.
2. Which component decides which node a new Pod runs on, and which one actually starts it?

Possible answers: 1. The node stops reporting; after a timeout the control plane marks it NotReady and its Pods are evicted; the Deployment's controller sees fewer ready Pods than desired and creates replacements, which the scheduler places on healthy nodes. Users may see brief errors until the Services stop sending traffic to the lost Pods. 2. The kube-scheduler chooses the node; the kubelet on that node starts the containers through the container runtime.

## Summary

- Kubernetes runs containers across many machines and keeps them in the state you declare.
- The control plane (API server, etcd, scheduler, controllers) manages the cluster; nodes run kubelet, a runtime and networking.
- Controllers reconcile desired state continuously; you change YAML, not containers.
- Use it when its benefits outweigh its complexity.

## Key terms

- **Cluster:** A control plane plus a set of nodes.
- **Node:** A machine that runs Pods.
- **Control plane:** The components that manage the cluster.
- **etcd:** The key-value store holding cluster state.
- **Controller:** A loop that makes actual state match desired state.
- **Desired state:** What you declared in an object's `spec`.
