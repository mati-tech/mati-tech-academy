---
title: Ingress and the Gateway API
module: 2
position: 3
minutes: 30
objectives:
  - Route HTTP traffic by host and path with an Ingress controller
  - Describe the Gateway API and its roles
  - Add automatic TLS certificates with cert-manager
  - Choose between Ingress, Gateway and LoadBalancer Services
skills: [kubernetes-networking-storage]
sources:
  - title: "Kubernetes documentation: Ingress"
    url: https://kubernetes.io/docs/concepts/services-networking/ingress/
  - title: "Kubernetes Gateway API documentation"
    url: https://gateway-api.sigs.k8s.io/
  - title: "cert-manager documentation"
    url: https://cert-manager.io/docs/
---

## Why this matters

A real application exposes several services over HTTPS: `shop.example.com` for the website, `/api` for the backend, `admin.example.com` for staff. You want one public entry point with TLS, not a load balancer per service. That's what Ingress and its successor, the Gateway API, provide.

## Ingress

An **Ingress** object holds HTTP routing rules; an **Ingress controller** (a proxy running in the cluster, such as ingress-nginx, Traefik, HAProxy, or a cloud controller) implements them. Without a controller, Ingress objects do nothing.

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: shop
spec:
  ingressClassName: nginx
  tls:
    - hosts: [shop.example.com]
      secretName: shop-tls
  rules:
    - host: shop.example.com
      http:
        paths:
          - path: /api
            pathType: Prefix
            backend:
              service: { name: api, port: { number: 8000 } }
          - path: /
            pathType: Prefix
            backend:
              service: { name: web, port: { number: 80 } }
```

The controller itself is exposed with one `LoadBalancer` Service (or NodePort), and DNS for `shop.example.com` points at it.

Note: the popular **ingress-nginx** controller project announced its retirement (best-effort maintenance ending in March 2026), which is one more reason new setups move to the Gateway API or to another maintained controller. Check the status of whichever controller you choose.

## The Gateway API

The **Gateway API** is the newer, more expressive standard (GA since 2023), supported by Envoy Gateway, Istio, Cilium, NGINX Gateway Fabric, Traefik, Kong and cloud load balancers. It splits responsibilities:

- **GatewayClass** (infrastructure provider): which implementation.
- **Gateway** (platform team): listeners, ports, TLS certificates.
- **HTTPRoute** (application teams): host and path routing to their Services.

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: public
  namespace: infra
spec:
  gatewayClassName: eg
  listeners:
    - name: https
      protocol: HTTPS
      port: 443
      hostname: "*.example.com"
      tls:
        certificateRefs: [{ name: wildcard-tls }]
      allowedRoutes:
        namespaces: { from: All }
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: shop
  namespace: shop
spec:
  parentRefs: [{ name: public, namespace: infra }]
  hostnames: [shop.example.com]
  rules:
    - matches: [{ path: { type: PathPrefix, value: /api } }]
      backendRefs: [{ name: api, port: 8000 }]
    - backendRefs:
        - { name: web, port: 80, weight: 90 }
        - { name: web-canary, port: 80, weight: 10 }       # traffic splitting for a canary
```

Header matching, redirects, rewrites and weighted traffic splitting are part of the standard, not controller-specific annotations as with Ingress.

## TLS with cert-manager

**cert-manager** obtains and renews certificates automatically, for example from Let's Encrypt:

```yaml
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    email: ops@example.com
    privateKeySecretRef: { name: letsencrypt-account }
    solvers:
      - http01:
          ingress: { ingressClassName: nginx }
```

Add the annotation `cert-manager.io/cluster-issuer: letsencrypt` to an Ingress (or reference a `Certificate` in a Gateway), and cert-manager creates and renews the `shop-tls` Secret. Use Let's Encrypt's **staging** server while testing to avoid rate limits.

## Which to use?

- **Gateway API** for new setups with a supported implementation.
- **Ingress** where existing tooling depends on it; it's stable and widely supported.
- **LoadBalancer Service** for non-HTTP traffic (TCP/UDP), or one simple service.

## Common mistakes

- **Creating Ingress objects with no controller installed.**
- **DNS pointing to a node or Pod IP** instead of the controller's load balancer.
- **Testing cert-manager against Let's Encrypt production** and hitting rate limits.
- **Relying on controller-specific annotations** that don't work if you switch controllers.

## Try it

1. Write the rules (in words) to send `example.org/` to `web:80`, `example.org/api` to `api:8000`, and `admin.example.org` to `admin:3000`.
2. Why does the Gateway API separate Gateway from HTTPRoute?

Possible answers: 1. Host `example.org`: path `/api` Prefix → Service `api` port 8000; path `/` Prefix → `web` port 80. Host `admin.example.org`: path `/` → `admin` port 3000. (Longer paths are matched before `/`.) 2. So the platform team controls the shared entry point (ports, TLS, which namespaces may attach) while application teams manage their own routes in their namespaces, with clear permissions for each role.

## Summary

- Ingress routes HTTP by host and path through an Ingress controller; one entry point serves many Services.
- The Gateway API is the newer standard with roles (GatewayClass, Gateway, HTTPRoute) and built-in features such as traffic splitting.
- cert-manager automates TLS certificates.
- Use Gateway or Ingress for HTTP, LoadBalancer Services for other protocols.

## Key terms

- **Ingress:** HTTP routing rules for traffic entering the cluster.
- **Ingress controller:** The proxy that implements Ingress rules.
- **Gateway API:** The newer Kubernetes standard for traffic routing.
- **HTTPRoute:** Gateway API routing rules for HTTP.
- **cert-manager:** A controller that issues and renews TLS certificates.
