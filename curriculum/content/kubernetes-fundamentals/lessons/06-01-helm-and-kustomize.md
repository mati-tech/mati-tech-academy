---
title: Helm and Kustomize
module: 6
position: 1
minutes: 35
objectives:
  - Install, upgrade and roll back applications with Helm charts
  - Write a simple chart with templates and values
  - Customise plain manifests per environment with Kustomize overlays
  - Choose between Helm and Kustomize
skills: [kubernetes-operations-security]
sources:
  - title: "Helm documentation: Using Helm"
    url: https://helm.sh/docs/intro/using_helm/
  - title: "Helm documentation: Chart template guide"
    url: https://helm.sh/docs/chart_template_guide/
  - title: "Kubernetes documentation: Declarative management with Kustomize"
    url: https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/
---

## Why this matters

A real application is a dozen manifests (Deployment, Service, Ingress, ConfigMap, HPA, PDB, NetworkPolicies…), and dev, staging and prod need slightly different versions: replicas, hostnames, resources. Copying files per environment drifts quickly. Helm and Kustomize generate the right manifests from one source, and Helm also installs thousands of ready-made applications.

## Helm: the package manager

A **chart** is a package of templated manifests; a **release** is an installed instance of a chart; **values** configure it.

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm search repo kube-prometheus-stack
helm show values prometheus-community/kube-prometheus-stack > values-default.yaml

helm install monitoring prometheus-community/kube-prometheus-stack \
  --namespace monitoring --create-namespace \
  --version 68.4.0 -f monitoring-values.yaml

helm list -A
helm upgrade monitoring prometheus-community/kube-prometheus-stack -n monitoring --version 68.4.0 -f monitoring-values.yaml
helm history monitoring -n monitoring
helm rollback monitoring 1 -n monitoring
helm uninstall monitoring -n monitoring
```

Always **pin `--version`** and keep your values file in Git. Many charts are also published as OCI artifacts (`helm install x oci://registry/charts/x --version 1.2.3`). Read a chart's templates before installing it in production: you're responsible for what it creates.

## Writing a chart

```bash
helm create shop-api          # creates a skeleton; delete what you don't need
```

```text
shop-api/
  Chart.yaml          # name, version (chart), appVersion (app)
  values.yaml         # defaults
  templates/
    deployment.yaml
    service.yaml
    _helpers.tpl
```

```yaml
# templates/deployment.yaml (excerpt)
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}
  labels:
    app.kubernetes.io/name: {{ .Chart.Name }}
    app.kubernetes.io/instance: {{ .Release.Name }}
spec:
  {{- if not .Values.autoscaling.enabled }}
  replicas: {{ .Values.replicaCount }}
  {{- end }}
  selector:
    matchLabels:
      app.kubernetes.io/instance: {{ .Release.Name }}
  template:
    metadata:
      labels:
        app.kubernetes.io/instance: {{ .Release.Name }}
      annotations:
        checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}
    spec:
      containers:
        - name: api
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
          resources:
            {{- toYaml .Values.resources | nindent 12 }}
```

```yaml
# values.yaml
replicaCount: 2
image:
  repository: ghcr.io/mati-tech/shop-api
  tag: "1.4.0"
autoscaling:
  enabled: false
resources:
  requests: { cpu: 200m, memory: 256Mi }
  limits: { memory: 512Mi }
```

The `checksum/config` annotation changes when the ConfigMap changes, triggering a rollout automatically.

```bash
helm lint ./shop-api
helm template shop ./shop-api -f values-prod.yaml      # render locally, review the YAML
helm upgrade --install shop ./shop-api -n shop -f values-prod.yaml --atomic --wait
```

`--atomic` rolls back automatically if the upgrade fails.

## Kustomize: patches, no templates

Kustomize is built into kubectl. You keep plain YAML in a **base** and apply **overlays** with changes per environment:

```text
k8s/
  base/
    deployment.yaml
    service.yaml
    kustomization.yaml
  overlays/
    dev/kustomization.yaml
    prod/
      kustomization.yaml
      replicas-patch.yaml
```

```yaml
# base/kustomization.yaml
resources: [deployment.yaml, service.yaml]
labels:
  - pairs: { app.kubernetes.io/part-of: shop }
    includeSelectors: false
```

```yaml
# overlays/prod/kustomization.yaml
resources: [../../base]
namespace: shop-prod
images:
  - name: ghcr.io/mati-tech/shop-api
    newTag: "1.4.0"
patches:
  - path: replicas-patch.yaml
configMapGenerator:
  - name: api-config
    literals: [LOG_LEVEL=warn]       # the generated name gets a content hash, so changes roll out
```

```yaml
# overlays/prod/replicas-patch.yaml
apiVersion: apps/v1
kind: Deployment
metadata: { name: api }
spec:
  replicas: 4
```

```bash
kubectl kustomize k8s/overlays/prod          # render
kubectl apply -k k8s/overlays/prod           # apply
```

## Which one?

- **Helm** to install third-party software (databases, ingress controllers, monitoring) and when you distribute your app to others, or need real logic in templates.
- **Kustomize** for your own apps when differences between environments are small; plain, readable YAML.
- They combine: Kustomize can render Helm charts (`helmCharts:`), and Argo CD and Flux support both.

## Common mistakes

- **Unpinned chart versions**, so the next install pulls a breaking release.
- **Huge values files** copied from defaults instead of only the overrides you need.
- **Templating everything**, making charts unreadable.
- **`helm upgrade` from a laptop** with values nobody committed.

## Try it

1. Write the Helm command to install chart `bitnami/redis` version 20.6.0 as release `cache` in namespace `shop`, with values from `redis-values.yaml`.
2. In a Kustomize overlay for staging, how do you change the image tag to `1.5.0-rc1` without editing the base?

Possible answers: 1. `helm install cache bitnami/redis --version 20.6.0 -n shop -f redis-values.yaml` (after `helm repo add bitnami ...`; check the chart's current distribution method, since some vendors now publish only OCI charts). 2. In `overlays/staging/kustomization.yaml`, add `images: [{ name: ghcr.io/mati-tech/shop-api, newTag: "1.5.0-rc1" }]` (or run `kustomize edit set image`).

## Summary

- Helm packages templated manifests as charts; releases are installed, upgraded and rolled back with pinned versions and values in Git.
- Kustomize customises plain YAML bases with overlays, patches, image tags and generators; built into kubectl.
- Use Helm for third-party software and distributed apps, Kustomize for simple per-environment differences; they combine.

## Key terms

- **Helm chart / release / values:** A package / an installed instance / its configuration.
- **Template:** A manifest with placeholders filled from values.
- **Kustomize base / overlay:** Shared manifests / environment-specific changes.
- **Patch:** A partial manifest merged into a base resource.
- **Generator:** Kustomize feature that creates ConfigMaps or Secrets with hashed names.
