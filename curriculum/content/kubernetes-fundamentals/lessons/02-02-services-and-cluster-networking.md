---
title: Services and cluster networking
module: 2
position: 2
minutes: 30
objectives:
  - Explain the Kubernetes networking model and why Pod IPs aren't used directly
  - Create ClusterIP, NodePort and LoadBalancer Services
  - Use cluster DNS names across namespaces
  - Debug a Service that doesn't send traffic to its Pods
skills: [kubernetes-networking-storage]
sources:
  - title: "Kubernetes documentation: Service"
    url: https://kubernetes.io/docs/concepts/services-networking/service/
  - title: "Kubernetes documentation: DNS for Services and Pods"
    url: https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/
  - title: "Kubernetes documentation: Debug Services"
    url: https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/
---

## Why this matters

Pods come and go, and each new Pod gets a new IP address. Your frontend can't hard-code the addresses of three API Pods that might be replaced in the next rollout. A **Service** gives a set of Pods one stable name and address and spreads traffic across whichever of them are ready.

## The networking model

- Every Pod gets its own IP; all Pods can reach all Pods across nodes without NAT (unless NetworkPolicies restrict it, lesson 5.2).
- A **CNI plugin** (Calico, Cilium, Flannel, or the cloud's own) implements this.
- **Services** provide stable virtual IPs; kube-proxy (or Cilium) routes Service traffic to Pod IPs.
- **CoreDNS** gives Services DNS names.

## ClusterIP: inside the cluster

```yaml
# service.yaml
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  type: ClusterIP              # the default
  selector:
    app: web                   # sends traffic to ready Pods with this label
  ports:
    - name: http
      port: 80                 # the Service's port
      targetPort: 80           # the container's port (can also be a named port)
```

```bash
kubectl apply -f service.yaml
kubectl get svc web
kubectl get endpointslices -l kubernetes.io/service-name=web      # the Pod IPs behind it
kubectl run tmp --rm -it --image=busybox:1.37 -- wget -qO- http://web
```

Only Pods whose labels match the selector **and** that are **ready** receive traffic.

## DNS names

A Service `web` in namespace `shop` is reachable as:

- `web` from Pods in the same namespace,
- `web.shop` from other namespaces,
- `web.shop.svc.cluster.local` fully qualified.

So your app's configuration uses `http://api:8000` or `postgres.data:5432`, never IP addresses.

## Reaching Services from outside

| Type | How | Use |
| --- | --- | --- |
| `NodePort` | Opens a port (30000–32767) on every node | Labs, on-premises with an external load balancer |
| `LoadBalancer` | Asks the cloud for an external load balancer with a public IP | Simple exposure on a cloud; one load balancer per Service (costly with many) |
| Ingress / Gateway | One entry point routing HTTP by host and path to many Services | Most web applications (next lesson) |

```yaml
spec:
  type: NodePort
  selector: { app: web }
  ports:
    - port: 80
      targetPort: 80
      nodePort: 30080          # the kind cluster from lesson 1.2 maps this to localhost:30080
```

On bare-metal clusters, **MetalLB** or similar provides `LoadBalancer` addresses. For testing, `kubectl port-forward svc/web 8080:80` tunnels a local port to a Service without exposing anything.

Other kinds: **headless** Services (`clusterIP: None`) return Pod IPs directly in DNS (used by StatefulSets); **ExternalName** maps a name to an external DNS name.

## Debugging a Service

When `curl http://web` fails, work down the chain:

1. **Does the name resolve?** `kubectl run tmp --rm -it --image=busybox:1.37 -- nslookup web`
2. **Does the Service have endpoints?** `kubectl get endpointslices -l kubernetes.io/service-name=web`. Empty means the **selector doesn't match** any ready Pod: compare `kubectl get pods --show-labels` with the Service selector, and check readiness.
3. **Is `targetPort` right?** It must be the port the container actually listens on.
4. **Does the app listen on `0.0.0.0`**, not `127.0.0.1`?
5. **NetworkPolicies** blocking traffic?

## Common mistakes

- **Selector typos** (`app: Web` vs `app: web`), leaving the Service with no endpoints.
- **`targetPort` set to the Service port** when the container listens elsewhere.
- **One `LoadBalancer` per microservice**, multiplying costs.
- **Hard-coding Pod IPs** in configuration.

## Try it

1. A Service `api` in namespace `backend` must be called from a Pod in `frontend`. What URL do you use?
2. `kubectl get endpointslices` for your Service shows no endpoints, though three Pods are running. Name two causes.

Possible answers: 1. `http://api.backend` (with the port if not 80), or `http://api.backend.svc.cluster.local`. 2. The Service's selector doesn't match the Pods' labels, or the Pods aren't ready (failing readiness probe). (Also possible: the Pods are in a different namespace from the Service.)

## Summary

- Services give Pods stable names and virtual IPs and balance traffic to ready, matching Pods.
- ClusterIP for internal traffic; NodePort and LoadBalancer for external access; Ingress or Gateway for HTTP routing.
- Use DNS names (`service.namespace`); debug through DNS, endpoints, ports, listen address and policies.

## Key terms

- **Service:** A stable network endpoint for a set of Pods.
- **ClusterIP / NodePort / LoadBalancer:** Internal-only / port on every node / cloud load balancer.
- **Selector:** Labels a Service uses to choose Pods.
- **EndpointSlice:** The list of Pod addresses behind a Service.
- **CoreDNS:** The cluster DNS server.
- **CNI:** Container Network Interface plugins that provide Pod networking.
