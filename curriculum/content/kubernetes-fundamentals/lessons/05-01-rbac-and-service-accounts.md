---
title: RBAC and service accounts
module: 5
position: 1
minutes: 30
objectives:
  - Explain authentication and authorisation in Kubernetes
  - Grant least-privilege access with Roles, ClusterRoles and bindings
  - Use service accounts for workloads and limit their tokens
  - Check and audit permissions with kubectl auth can-i
skills: [kubernetes-operations-security]
sources:
  - title: "Kubernetes documentation: Using RBAC Authorization"
    url: https://kubernetes.io/docs/reference/access-authn-authz/rbac/
  - title: "Kubernetes documentation: Service Accounts"
    url: https://kubernetes.io/docs/concepts/security/service-accounts/
  - title: "Kubernetes documentation: RBAC good practices"
    url: https://kubernetes.io/docs/concepts/security/rbac-good-practices/
---

## Why this matters

Whoever can talk to the Kubernetes API with enough rights controls every application in the cluster, and often the cloud account behind it. Developers need to deploy to their namespace, CI needs to apply manifests, and some Pods need to read the API, but none of them needs `cluster-admin`. **RBAC** (role-based access control) is how you give each exactly what it needs.

## Who is asking? Authentication

Kubernetes has no user database. **People** authenticate through certificates, or (much better) through **OIDC** with your identity provider (Entra ID, Google, Keycloak) or the cloud's IAM integration (EKS access entries, AKS with Entra ID, GKE with Google accounts). **Workloads** authenticate as **service accounts**, which are Kubernetes objects.

## What may they do? Roles and bindings

- A **Role** lists allowed **verbs** (`get`, `list`, `watch`, `create`, `update`, `patch`, `delete`) on **resources** in one namespace.
- A **ClusterRole** is the same cluster-wide, or a reusable set of rules.
- A **RoleBinding** grants a Role (or ClusterRole) to subjects **within a namespace**.
- A **ClusterRoleBinding** grants a ClusterRole across the whole cluster. Use rarely.

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: deployer
  namespace: shop
rules:
  - apiGroups: ["apps"]
    resources: ["deployments"]
    verbs: ["get", "list", "watch", "create", "update", "patch"]
  - apiGroups: [""]
    resources: ["services", "configmaps", "pods", "pods/log"]
    verbs: ["get", "list", "watch", "create", "update", "patch"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: shop-developers
  namespace: shop
subjects:
  - kind: Group
    name: shop-developers            # group from your identity provider
    apiGroup: rbac.authorization.k8s.io
roleRef:
  kind: Role
  name: deployer
  apiGroup: rbac.authorization.k8s.io
```

Built-in ClusterRoles you can bind in a namespace: `view` (read, no Secrets), `edit` (change most things), `admin` (manage the namespace including RBAC), and `cluster-admin` (everything; keep for break-glass).

```yaml
# read-only access to the shop namespace for the support team
kind: RoleBinding
apiVersion: rbac.authorization.k8s.io/v1
metadata: { name: support-view, namespace: shop }
subjects: [{ kind: Group, name: support, apiGroup: rbac.authorization.k8s.io }]
roleRef: { kind: ClusterRole, name: view, apiGroup: rbac.authorization.k8s.io }
```

RBAC only **adds** permissions; there are no deny rules. Bind to **groups**, not individual users.

## Dangerous permissions

Some rights are almost equivalent to full control:

- `create` on `pods` (or Deployments) in a namespace: can run any image with that namespace's service accounts and mount its Secrets.
- `get`/`list` on `secrets`.
- `escalate`, `bind`, `impersonate`.
- `nodes/proxy`, and anything with `*` verbs or resources.
- Access to the cloud identity that manages the cluster.

## Service accounts

Every namespace has a `default` service account; every Pod runs as one. Create one per application, give it only what it needs (often nothing), and turn off the API token where the app doesn't call the API:

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: shop-api
  namespace: shop
automountServiceAccountToken: false
---
# in the Deployment's Pod template
spec:
  serviceAccountName: shop-api
```

Tokens are short-lived and projected into Pods automatically when mounting is enabled. Service accounts can also be linked to **cloud identities** (EKS Pod Identity / IRSA, AKS Workload Identity, GKE Workload Identity), so a Pod can read from a storage bucket without any stored keys.

## Checking permissions

```bash
kubectl auth can-i create deployments -n shop
kubectl auth can-i list secrets -n shop --as=system:serviceaccount:shop:shop-api
kubectl auth can-i --list -n shop --as=jane@example.com --as-group=shop-developers
kubectl get rolebindings,clusterrolebindings -A -o wide | grep -i shop
```

Enable **audit logging** (managed clusters provide it as an option) to see who did what.

## Common mistakes

- **Everyone gets `cluster-admin`** "for now".
- **CI pipelines with cluster-admin kubeconfigs** stored as long-lived secrets.
- **Apps using the `default` service account** with an API token they never need.
- **Granting `secrets` read access** broadly.

## Try it

1. A monitoring tool needs to read Pods and Services in all namespaces, nothing else. What do you create?
2. Why is `create pods` in a namespace a powerful permission?

Possible answers: 1. A ServiceAccount for the tool, a ClusterRole with `get`, `list`, `watch` on `pods` and `services` (and `endpointslices` if needed), and a ClusterRoleBinding to the service account. 2. A Pod can use any service account in the namespace and mount any Secret there, run arbitrary code, and possibly (without Pod Security) run privileged containers that reach the node. So it effectively grants everything those identities and Secrets can do.

## Summary

- People authenticate through OIDC or cloud IAM; workloads use service accounts.
- Roles and ClusterRoles define verbs on resources; RoleBindings grant them per namespace, ClusterRoleBindings cluster-wide.
- Use built-in `view`/`edit`/`admin`, bind to groups, avoid dangerous permissions and cluster-admin.
- Give each app its own service account, disable unneeded tokens, use workload identity for cloud access, and check with `kubectl auth can-i`.

## Key terms

- **RBAC:** Role-based access control.
- **Role / ClusterRole:** A set of permissions in a namespace / cluster-wide.
- **RoleBinding / ClusterRoleBinding:** Grants a role to users, groups or service accounts.
- **Service account:** An identity for processes running in Pods.
- **Workload identity:** Linking a service account to a cloud identity without stored keys.
