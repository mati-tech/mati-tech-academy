---
title: ConfigMaps and Secrets
module: 3
position: 1
minutes: 30
objectives:
  - Store configuration in ConfigMaps and pass it as environment variables or files
  - Use Secrets and understand their real protection level
  - Roll out configuration changes safely
  - Manage secrets with external secret stores or encryption in Git
skills: [kubernetes-workloads, kubernetes-operations-security]
sources:
  - title: "Kubernetes documentation: ConfigMaps"
    url: https://kubernetes.io/docs/concepts/configuration/configmap/
  - title: "Kubernetes documentation: Secrets"
    url: https://kubernetes.io/docs/concepts/configuration/secret/
  - title: "External Secrets Operator documentation"
    url: https://external-secrets.io/latest/
---

## Why this matters

The same image should run in dev, staging and production; only its configuration changes. Kubernetes keeps configuration (log level, feature flags, URLs) and secrets (passwords, API keys) outside the image, so you can change them without rebuilding, and keep secrets away from code.

## ConfigMaps

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: api-config
data:
  LOG_LEVEL: "info"
  DATABASE_HOST: "postgres.data"
  FEATURE_NEW_CHECKOUT: "false"
  app.toml: |
    [server]
    port = 8000
    timeout_seconds = 30
```

Use it as environment variables or as files:

```yaml
spec:
  containers:
    - name: api
      image: ghcr.io/mati-tech/shop-api:1.4.0
      envFrom:
        - configMapRef: { name: api-config }          # every key becomes an env variable
      env:
        - name: NEW_CHECKOUT_ENABLED          # one key under a different name
          valueFrom:
            configMapKeyRef: { name: api-config, key: FEATURE_NEW_CHECKOUT }
      volumeMounts:
        - name: config
          mountPath: /etc/shop                        # app.toml appears as /etc/shop/app.toml
          readOnly: true
  volumes:
    - name: config
      configMap:
        name: api-config
        items: [{ key: app.toml, path: app.toml }]
```

Create from files with `kubectl create configmap api-config --from-file=app.toml --dry-run=client -o yaml`.

**Changes:** environment variables are read only at container start, so a changed ConfigMap needs a restart (`kubectl rollout restart deploy/api`). Mounted files update automatically after a delay, but only if your app re-reads them. A clean pattern is **immutable, versioned ConfigMaps** (`api-config-v7`, `immutable: true`): changing the name in the Deployment triggers a normal rolling update with an easy rollback. Kustomize and Helm can do this automatically by adding a content hash to the name.

## Secrets

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: api-secrets
type: Opaque
stringData:                     # plain text in the manifest; stored base64-encoded
  DATABASE_PASSWORD: "change-me"
```

```yaml
env:
  - name: DATABASE_PASSWORD
    valueFrom:
      secretKeyRef: { name: api-secrets, key: DATABASE_PASSWORD }
```

Other types: `kubernetes.io/tls` (certificate and key), `kubernetes.io/dockerconfigjson` (registry credentials used as `imagePullSecrets`).

**How protected are Secrets?** Less than the name suggests:

- base64 is **encoding, not encryption**: `kubectl get secret api-secrets -o jsonpath='{.data.DATABASE_PASSWORD}' | base64 -d` reveals it.
- They're stored in etcd, unencrypted unless **encryption at rest** is enabled (managed clusters usually offer it, often with a cloud KMS key).
- Anyone who can create Pods in the namespace can mount and read them.

So: enable encryption at rest, restrict `get`/`list` on Secrets with RBAC (lesson 5.1), prefer mounting as files over environment variables (env vars leak into crash dumps and child processes), and **never commit plain Secret manifests to Git**.

## Secrets in a GitOps world

Options to keep secrets out of plain Git:

- **External Secrets Operator:** an `ExternalSecret` object references a value in AWS Secrets Manager, Azure Key Vault, Google Secret Manager, HashiCorp Vault and others; the operator creates and refreshes the Kubernetes Secret.
- **Sealed Secrets:** encrypt with the cluster's public key; only the controller in the cluster can decrypt; the encrypted file is safe in Git.
- **SOPS** (with age or a cloud KMS): encrypted values in YAML, decrypted by Flux, Argo CD plugins or Helm secrets.
- **Secrets Store CSI Driver:** mounts secrets directly from a vault as files.

```yaml
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata:
  name: api-secrets
spec:
  refreshInterval: 1h
  secretStoreRef: { name: aws-secrets, kind: ClusterSecretStore }
  target: { name: api-secrets }
  data:
    - secretKey: DATABASE_PASSWORD
      remoteRef: { key: prod/shop/db, property: password }
```

## Common mistakes

- **Secrets in ConfigMaps**, or plain Secret YAML in Git.
- **Assuming base64 is encryption.**
- **Changing a ConfigMap and expecting env variables to update** without a restart.
- **Broad RBAC** letting everyone read Secrets.

## Try it

1. You change `LOG_LEVEL` in a ConfigMap used with `envFrom`. Nothing changes in the running app. Why, and how do you apply it?
2. A teammate wants to commit `secret.yaml` with the production database password, "because it's base64". What do you suggest?

Possible answers: 1. Environment variables are set when the container starts; restart the Pods (`kubectl rollout restart deploy/api`), or use versioned ConfigMap names so the change triggers a rollout. 2. base64 isn't protection; anyone with repository access could decode it. Store the password in a secret manager and sync it with External Secrets (or encrypt it with Sealed Secrets/SOPS), and rotate the password if it was ever committed.

## Summary

- ConfigMaps hold non-secret configuration as env variables or files; versioned, immutable ConfigMaps make changes clean rollouts.
- Secrets are base64-encoded, not encrypted: enable encryption at rest, restrict access, prefer file mounts.
- Keep secrets out of plain Git with External Secrets, Sealed Secrets, SOPS or the CSI driver.

## Key terms

- **ConfigMap:** An object holding non-secret configuration data.
- **Secret:** An object for sensitive data, stored base64-encoded.
- **Encryption at rest:** Encrypting Secrets in etcd.
- **imagePullSecret:** Registry credentials used to pull private images.
- **External Secrets Operator:** Syncs secrets from external stores into Kubernetes Secrets.
