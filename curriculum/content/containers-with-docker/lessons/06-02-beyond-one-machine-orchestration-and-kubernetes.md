---
title: "Beyond one machine: orchestration and Kubernetes"
module: 6
position: 2
minutes: 30
objectives:
  - Explain what an orchestrator does that Docker on one host doesn't
  - Describe Kubernetes pods, deployments and services
  - Read a simple Kubernetes manifest
  - Decide when you need Kubernetes and when you don't
skills: [docker-containers]
sources:
  - title: "Kubernetes documentation: Overview"
    url: https://kubernetes.io/docs/concepts/overview/
  - title: "Kubernetes documentation: Deployments"
    url: https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
  - title: "Kubernetes documentation: Service"
    url: https://kubernetes.io/docs/concepts/services-networking/service/
---

## Why this matters

Docker and Compose run containers on **one** machine. If that machine dies, everything stops. When an app needs several servers, automatic recovery, scaling with traffic and updates without downtime, you need an **orchestrator**. Kubernetes is the most widely used one, and you'll meet it in job descriptions and in larger companies.

## What an orchestrator does

You describe the **desired state** ("run 3 copies of shop-api version 2.1.0, reachable as `shop-api`"), and the orchestrator keeps reality matching it:

- **Scheduling:** chooses which machine (node) runs each container, based on free resources.
- **Self-healing:** restarts crashed containers and replaces those on failed machines.
- **Scaling:** runs more or fewer copies, manually or automatically.
- **Rolling updates:** replaces copies gradually with a new version, and can roll back.
- **Service discovery and load balancing:** a stable name and address in front of changing containers.
- **Configuration and secrets:** delivered to containers at run time.

## Kubernetes in a few words

A Kubernetes **cluster** has a **control plane** (which stores the desired state and makes decisions) and **nodes** (machines that run your containers). You talk to it with `kubectl` and YAML **manifests**.

The main objects:

- **Pod:** the smallest unit; one container (sometimes a few tightly coupled ones) with its own IP address. Pods are disposable.
- **Deployment:** keeps a number of identical pods running and handles rolling updates.
- **Service:** a stable name and virtual IP that load-balances across the matching pods.
- **ConfigMap / Secret:** configuration and sensitive values for pods.
- **Ingress** (or the newer Gateway API): routes outside HTTP traffic to services.

A minimal manifest for the API:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: shop-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: shop-api
  template:
    metadata:
      labels:
        app: shop-api
    spec:
      containers:
        - name: api
          image: ghcr.io/mati-tech/shop-api:2.1.0
          ports:
            - containerPort: 8000
          readinessProbe:
            httpGet:
              path: /health
              port: 8000
---
apiVersion: v1
kind: Service
metadata:
  name: shop-api
spec:
  selector:
    app: shop-api
  ports:
    - port: 80
      targetPort: 8000
```

`kubectl apply -f shop-api.yaml` sends it to the cluster. The Deployment creates 3 pods labelled `app: shop-api`; the Service finds them by that label and makes them reachable inside the cluster as `shop-api` on port 80. The **readiness probe** means traffic only goes to pods whose `/health` answers. Change the image tag and apply again: Kubernetes performs a rolling update.

Notice how much you already know: images, tags, ports, environment variables, health checks and "containers are replaceable" are the same ideas.

## Trying it locally

Docker Desktop can enable a single-node Kubernetes cluster in its settings. Other options are `kind` (Kubernetes in Docker) and `minikube`. In production, most teams use a managed service (Amazon EKS, Google GKE, Azure AKS, or Kubernetes from regional cloud providers) rather than running the control plane themselves.

## Do you need it?

Kubernetes is powerful and complex: learning it, securing it and running it takes real time. Many apps don't need it:

| Situation | Good fit |
| --- | --- |
| One small app, low traffic | One server with Compose, or a platform such as Render |
| Several services, want no servers to manage | A container platform (Cloud Run, Render, Fly.io, Azure Container Apps) |
| Many services, several teams, need fine control and portability | Kubernetes (usually managed) |

Docker Swarm, built into Docker, is a simpler orchestrator that uses Compose-like files; it's less common today but still used for small clusters.

## Common mistakes

- **Adopting Kubernetes for a single small app** and spending more time on the cluster than the product.
- **Treating pods as permanent.** They're replaced constantly; keep data in volumes or external databases.
- **No readiness or liveness probes**, so traffic goes to pods that aren't ready.
- **Using `latest` image tags** in manifests, which makes rollouts unpredictable.

## Try it

1. In the manifest above, what would you change to run 5 copies of version 2.2.0?
2. A three-person team runs one Flask app and one PostgreSQL database with modest traffic. Do they need Kubernetes? What would you suggest?

Possible answers: 1. `replicas: 5` and `image: ghcr.io/mati-tech/shop-api:2.2.0`, then `kubectl apply -f shop-api.yaml`. 2. Probably not: a managed platform (or one server with Compose) plus a managed PostgreSQL database is simpler and cheaper; revisit when they have many services or scaling needs.

## Summary

- Orchestrators keep a desired state across many machines: scheduling, self-healing, scaling, rolling updates, discovery.
- Kubernetes building blocks: pods, deployments, services, ConfigMaps/Secrets, ingress.
- Manifests describe objects; `kubectl apply` submits them.
- Use the simplest platform that meets your needs; Kubernetes is for when you really need it.

## Key terms

- **Orchestrator:** Software that runs and manages containers across many machines.
- **Desired state:** A description of what should run, which the system maintains.
- **Pod:** Kubernetes' smallest deployable unit.
- **Deployment:** A Kubernetes object that manages identical pods and their updates.
- **Service:** A stable network name and address for a set of pods.
- **Readiness probe:** A check deciding whether a pod receives traffic.
