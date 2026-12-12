---
title: Your first cluster and kubectl
module: 1
position: 2
minutes: 35
objectives:
  - Create a local multi-node cluster with kind
  - Configure kubectl contexts and namespaces
  - Use get, describe, apply, delete, logs and explain
  - Work declaratively with YAML files
skills: [kubernetes-workloads]
sources:
  - title: "kind: Quick start"
    url: https://kind.sigs.k8s.io/docs/user/quick-start/
  - title: "Kubernetes documentation: kubectl Quick Reference"
    url: https://kubernetes.io/docs/reference/kubectl/quick-reference/
  - title: "Kubernetes documentation: Install kubectl"
    url: https://kubernetes.io/docs/tasks/tools/
---

## Why this matters

You'll spend most of your Kubernetes time in `kubectl`. A local cluster on your laptop is free, starts in a minute, and can be destroyed and recreated at will, perfect for learning and for testing manifests before they reach a real cluster.

## Install the tools

- **Docker** (or Podman) running.
- **kubectl:** from kubernetes.io/docs/tasks/tools (`winget install Kubernetes.kubectl`, `brew install kubectl`, or the Linux binary).
- **kind** ("Kubernetes in Docker"): runs each node as a container. Alternatives: **minikube**, **k3d** (k3s in Docker), or Docker Desktop's built-in Kubernetes.

## Create a cluster

```yaml
# kind-config.yaml: one control-plane and two worker nodes
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
  - role: control-plane
    extraPortMappings:
      - containerPort: 30080
        hostPort: 30080
  - role: worker
  - role: worker
```

```bash
kind create cluster --name lab --config kind-config.yaml
kubectl cluster-info
kubectl get nodes -o wide
```

`kubectl get nodes` lists `lab-control-plane`, `lab-worker` and `lab-worker2`, all `Ready` after a short wait. Delete everything later with `kind delete cluster --name lab`.

## kubeconfig and contexts

kubectl reads `~/.kube/config`, which lists **clusters**, **users** (credentials) and **contexts** (a cluster + user + default namespace). kind adds a context `kind-lab`.

```bash
kubectl config get-contexts
kubectl config use-context kind-lab
kubectl config set-context --current --namespace=dev     # default namespace for this context
```

Always check which context you're in before changing anything; tools like `kubectx`/`kubens` and a shell prompt showing the context prevent "I deleted production" moments.

## The essential commands

```bash
kubectl get pods                       # list (in the current namespace)
kubectl get pods -A                    # all namespaces
kubectl get deploy,svc -n kube-system  # several types in one namespace
kubectl get pod web -o yaml            # full object, including status
kubectl describe pod web               # human summary + recent events (first stop when debugging)
kubectl logs web                       # container output; -f to follow, --previous after a crash
kubectl exec -it web -- sh             # shell inside the container
kubectl apply -f app.yaml              # create or update from a file (declarative)
kubectl delete -f app.yaml             # delete what the file describes
kubectl explain deployment.spec.strategy   # built-in documentation for any field
kubectl api-resources                  # all object types and short names (po, deploy, svc, cm…)
```

Imperative shortcuts are handy for experiments and for generating YAML:

```bash
kubectl create deployment hello --image=nginx:1.27 --replicas=2
kubectl create deployment hello --image=nginx:1.27 --dry-run=client -o yaml > hello.yaml
```

## Declarative workflow

For anything real, keep YAML files in Git and use `apply`:

```bash
kubectl diff -f k8s/          # what would change?
kubectl apply -f k8s/         # apply every file in the folder
```

`apply` creates objects that don't exist and updates those that do, so re-running it is safe (idempotent). Editing live objects with `kubectl edit` or `kubectl scale` works, but the change isn't in Git and will be overwritten by the next `apply`.

## Output tricks

```bash
kubectl get pods -o wide                         # node and IP
kubectl get pods -l app=shop-api                 # by label
kubectl get pods --watch                         # live updates
kubectl get pods -o jsonpath='{.items[*].metadata.name}'
kubectl get events --sort-by=.lastTimestamp      # recent cluster events
```

## Common mistakes

- **Working in the wrong context or namespace.**
- **Fixing things with `kubectl edit`** and forgetting to update the YAML in Git.
- **Ignoring `describe` and events**, which usually say exactly what's wrong.
- **Deleting the whole namespace** to "clean up" a test in a shared cluster.

## Try it

1. Generate the YAML for a Deployment named `api` using image `nginx:1.27` with 3 replicas, without creating it.
2. Which command shows why a Pod is stuck in `Pending`?

Possible answers: 1. `kubectl create deployment api --image=nginx:1.27 --replicas=3 --dry-run=client -o yaml > api.yaml`. 2. `kubectl describe pod <name>`: the Events at the bottom explain it (for example "0/3 nodes are available: insufficient memory" or an unbound PersistentVolumeClaim).

## Summary

- kind, minikube or k3d give you a free local cluster; kubectl talks to the API server.
- kubeconfig contexts select cluster, user and namespace; check them before every change.
- `get`, `describe`, `logs`, `exec`, `apply`, `delete`, `explain` cover most daily work.
- Keep YAML in Git and apply it declaratively; use imperative commands to experiment or generate YAML.

## Key terms

- **kubectl:** The command-line client for the Kubernetes API.
- **kubeconfig:** The file with clusters, credentials and contexts.
- **Context:** A named combination of cluster, user and namespace.
- **Manifest:** A YAML file describing Kubernetes objects.
- **kind:** A tool that runs Kubernetes clusters in Docker containers.
