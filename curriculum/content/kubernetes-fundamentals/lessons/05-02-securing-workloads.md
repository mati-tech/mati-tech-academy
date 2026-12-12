---
title: Securing workloads
module: 5
position: 2
minutes: 35
objectives:
  - Enforce Pod Security Standards on namespaces
  - Harden containers with securityContext settings
  - Restrict network traffic with NetworkPolicies
  - Control which images may run and scan them
skills: [kubernetes-operations-security, container-security]
sources:
  - title: "Kubernetes documentation: Pod Security Standards"
    url: https://kubernetes.io/docs/concepts/security/pod-security-standards/
  - title: "Kubernetes documentation: Network Policies"
    url: https://kubernetes.io/docs/concepts/services-networking/network-policies/
  - title: "Kubernetes documentation: Security checklist"
    url: https://kubernetes.io/docs/concepts/security/security-checklist/
  - title: "NSA/CISA: Kubernetes Hardening Guide"
    url: https://media.defense.gov/2022/Aug/29/2003066362/-1/-1/0/CTR_KUBERNETES_HARDENING_GUIDANCE_1.2_20220829.PDF
---

## Why this matters

If an attacker exploits a vulnerability in one web app, what can they reach next? In an unhardened cluster: possibly the node (through a privileged container), every other Pod (open network), and the cloud account (through credentials). Pod security settings, network policies and image controls contain a compromise to the one container where it happened.

## Pod Security Standards

Three built-in levels, enforced per namespace by **Pod Security Admission**:

- **Privileged:** no restrictions (for system components only).
- **Baseline:** blocks known dangerous settings (privileged containers, host namespaces, hostPath volumes).
- **Restricted:** also requires non-root, dropping all capabilities, no privilege escalation and a seccomp profile. The target for applications.

```bash
kubectl label namespace shop \
  pod-security.kubernetes.io/enforce=restricted \
  pod-security.kubernetes.io/warn=restricted \
  pod-security.kubernetes.io/audit=restricted
```

Start with `warn`/`audit` on existing namespaces, fix what's reported, then `enforce`.

## A hardened container

```yaml
spec:
  automountServiceAccountToken: false
  securityContext:
    runAsNonRoot: true
    runAsUser: 10001
    fsGroup: 10001
    seccompProfile: { type: RuntimeDefault }
  containers:
    - name: api
      image: ghcr.io/mati-tech/shop-api@sha256:3b4f…    # pinned by digest
      securityContext:
        allowPrivilegeEscalation: false
        readOnlyRootFilesystem: true
        capabilities: { drop: ["ALL"] }
      volumeMounts:
        - { name: tmp, mountPath: /tmp }              # writable scratch space
  volumes:
    - name: tmp
      emptyDir: {}
```

Each setting removes an attacker option: no root, no gaining privileges, no Linux capabilities, a read-only filesystem (no dropping tools onto disk), a seccomp filter on system calls. Build images that work this way (non-root user in the Dockerfile, as in the Docker course).

Never use `privileged: true`, `hostNetwork`, `hostPID` or `hostPath` for applications.

## NetworkPolicies

By default, every Pod can talk to every Pod. **NetworkPolicies** (enforced by the CNI plugin: Calico, Cilium and most cloud CNIs; not all plugins support them) restrict that. A common pattern is **default deny**, then allow what's needed:

```yaml
# 1. deny all ingress and egress in the namespace
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: { name: default-deny, namespace: shop }
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
---
# 2. allow DNS for all Pods
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: { name: allow-dns, namespace: shop }
spec:
  podSelector: {}
  policyTypes: [Egress]
  egress:
    - to:
        - namespaceSelector: { matchLabels: { kubernetes.io/metadata.name: kube-system } }
          podSelector: { matchLabels: { k8s-app: kube-dns } }
      ports: [{ protocol: UDP, port: 53 }, { protocol: TCP, port: 53 }]
---
# 3. the API accepts traffic only from the web Pods and the ingress controller, on port 8000
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: { name: api-ingress, namespace: shop }
spec:
  podSelector: { matchLabels: { app: api } }
  policyTypes: [Ingress]
  ingress:
    - from:
        - podSelector: { matchLabels: { app: web } }
        - namespaceSelector: { matchLabels: { kubernetes.io/metadata.name: ingress } }
      ports: [{ protocol: TCP, port: 8000 }]
---
# 4. the API may connect to the database namespace on 5432
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: { name: api-egress-db, namespace: shop }
spec:
  podSelector: { matchLabels: { app: api } }
  policyTypes: [Egress]
  egress:
    - to:
        - namespaceSelector: { matchLabels: { kubernetes.io/metadata.name: data } }
          podSelector: { matchLabels: { app: postgres } }
      ports: [{ protocol: TCP, port: 5432 }]
```

Policies are additive allow lists. Remember DNS when you deny egress, and block access to the cloud **metadata endpoint** (169.254.169.254) from Pods that don't need it.

## Images and admission control

- **Trusted registries only**, images **pinned by digest** or immutable tags, regularly **scanned** (Trivy, Grype, registry scanning) and rebuilt for fixes.
- **Signed images** (Sigstore cosign) verified at admission.
- **Policy engines** (Kyverno, OPA Gatekeeper, or built-in **ValidatingAdmissionPolicy**) enforce rules: required labels, no `latest` tag, only approved registries, resource requests present.

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata: { name: disallow-latest-tag }
spec:
  validationFailureAction: Enforce
  rules:
    - name: require-pinned-tag
      match: { any: [{ resources: { kinds: [Pod] } }] }
      validate:
        message: "Images must not use the latest tag."
        pattern:
          spec:
            containers:
              - image: "!*:latest"
```

## Cluster-level basics

Keep Kubernetes and nodes **up to date** (minor versions are supported for about 14 months), restrict access to the API server (private endpoint or IP allow list), enable Secret encryption at rest and audit logs, and run a runtime detection tool such as **Falco** for suspicious behaviour.

## Common mistakes

- **Privileged containers "to make it work".**
- **No NetworkPolicies**, so one compromised Pod can reach the database directly.
- **Default deny without allowing DNS**, breaking everything.
- **Unscanned images from random registries.**

## Try it

1. A Pod fails to start after enabling `restricted` Pod Security: "must set securityContext.runAsNonRoot=true". What do you change?
2. After applying `default-deny`, the API can't resolve `postgres.data`. Why?

Possible answers: 1. Set `runAsNonRoot: true` (and a non-root `runAsUser`) in the Pod's securityContext, plus the other restricted settings (`allowPrivilegeEscalation: false`, drop ALL capabilities, seccomp RuntimeDefault), and make sure the image runs as a non-root user. 2. Default deny blocks egress, including DNS to CoreDNS in `kube-system`; add the allow-dns policy (UDP and TCP 53).

## Summary

- Enforce Pod Security Standards (restricted for apps) per namespace.
- Harden containers: non-root, no privilege escalation, drop capabilities, read-only filesystem, seccomp.
- NetworkPolicies with default deny plus explicit allows contain attackers; allow DNS.
- Use trusted, scanned, signed, pinned images and admission policies; keep the cluster patched and audited.

## Key terms

- **Pod Security Standards:** Privileged, Baseline and Restricted security levels for Pods.
- **securityContext:** Pod and container security settings.
- **Capabilities:** Fine-grained Linux root privileges.
- **NetworkPolicy:** Rules for which traffic Pods may send and receive.
- **Admission controller:** Checks or changes requests before objects are stored.
- **Image digest:** An immutable content hash identifying an exact image.
