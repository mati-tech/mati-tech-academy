---
title: Persistent storage and StatefulSets
module: 3
position: 2
minutes: 35
objectives:
  - Explain ephemeral vs persistent storage in Pods
  - Request storage with PersistentVolumeClaims and StorageClasses
  - Run stateful applications with StatefulSets and headless Services
  - Decide when to run a database in Kubernetes and how to back it up
skills: [kubernetes-networking-storage]
sources:
  - title: "Kubernetes documentation: Persistent Volumes"
    url: https://kubernetes.io/docs/concepts/storage/persistent-volumes/
  - title: "Kubernetes documentation: StatefulSets"
    url: https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/
  - title: "Kubernetes documentation: Storage Classes"
    url: https://kubernetes.io/docs/concepts/storage/storage-classes/
---

## Why this matters

A container's filesystem disappears when the container is replaced, which happens at every rollout, crash or node failure. Databases, uploaded files and queues need storage that survives. Kubernetes separates **asking for storage** (a claim) from **providing it** (a volume), so the same manifest works on any cloud or on-premises.

## Volume types in brief

- `emptyDir`: scratch space shared by a Pod's containers; deleted with the Pod.
- `configMap`, `secret`: configuration as files (lesson 3.1).
- **PersistentVolumeClaim (PVC):** durable storage that outlives Pods.

## PVCs, PVs and StorageClasses

- A **PersistentVolume (PV)** is a piece of storage (a cloud disk, an NFS export, a local disk).
- A **PersistentVolumeClaim (PVC)** is a request: "10 GiB, ReadWriteOnce, class `standard`".
- A **StorageClass** describes how to create PVs on demand through a **CSI driver** (AWS EBS, Azure Disk, GCE PD, Longhorn, Ceph, local-path in kind). This is **dynamic provisioning**: create a PVC and a disk appears.

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: uploads
spec:
  accessModes: [ReadWriteOnce]
  storageClassName: standard          # kind's default; check with: kubectl get storageclass
  resources:
    requests:
      storage: 5Gi
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: files
spec:
  replicas: 1
  strategy: { type: Recreate }        # an RWO disk can attach to only one node at a time
  selector: { matchLabels: { app: files } }
  template:
    metadata: { labels: { app: files } }
    spec:
      containers:
        - name: app
          image: nginx:1.27
          volumeMounts:
            - { name: data, mountPath: /usr/share/nginx/html }
      volumes:
        - name: data
          persistentVolumeClaim: { claimName: uploads }
```

**Access modes:** `ReadWriteOnce` (one node; typical cloud disks), `ReadWriteOncePod` (one Pod), `ReadOnlyMany`, `ReadWriteMany` (many nodes; needs shared file storage such as NFS, EFS, Azure Files, CephFS).

**Reclaim policy:** `Delete` (default for dynamic: deleting the PVC deletes the disk and its data) or `Retain`. For important data use a StorageClass with `Retain`, and back up anyway.

`allowVolumeExpansion: true` lets you grow a PVC by editing its size.

## StatefulSets

Deployments treat Pods as interchangeable. Databases and clustered systems need **stable identity**: a fixed name, stable DNS and their own disk. **StatefulSets** provide that:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: postgres
spec:
  clusterIP: None                   # headless: DNS returns Pod addresses
  selector: { app: postgres }
  ports: [{ port: 5432 }]
---
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: postgres
spec:
  serviceName: postgres
  replicas: 1
  selector: { matchLabels: { app: postgres } }
  template:
    metadata: { labels: { app: postgres } }
    spec:
      containers:
        - name: postgres
          image: postgres:17
          env:
            - name: POSTGRES_PASSWORD
              valueFrom: { secretKeyRef: { name: postgres, key: password } }
            - name: PGDATA
              value: /var/lib/postgresql/data/pgdata
          ports: [{ containerPort: 5432 }]
          volumeMounts:
            - { name: data, mountPath: /var/lib/postgresql/data }
  volumeClaimTemplates:
    - metadata: { name: data }
      spec:
        accessModes: [ReadWriteOnce]
        resources: { requests: { storage: 10Gi } }
```

Each replica gets a stable name (`postgres-0`, `postgres-1`), a DNS name (`postgres-0.postgres.default.svc.cluster.local`) and **its own PVC** (`data-postgres-0`) that follows it when it's rescheduled. Pods start and stop in order. Deleting the StatefulSet **doesn't** delete the PVCs, protecting data by default.

Replication between database replicas isn't automatic: that's the database's job. Use an **operator** (CloudNativePG for PostgreSQL, Percona, Strimzi for Kafka) that knows how to run, fail over and back up the specific system.

## Should the database run in Kubernetes?

- **Managed database service** (RDS, Cloud SQL, Azure Database): simplest and most reliable for most teams.
- **Operator in Kubernetes:** good when you need portability, on-premises, or many databases, and have the skills.
- **Plain StatefulSet:** fine for dev and test.

Whichever you choose: **backups** (logical dumps or the operator's backups to object storage, and volume snapshots with `VolumeSnapshot`) and tested restores.

## Common mistakes

- **Data in the container filesystem or `emptyDir`**, lost at the next restart.
- **`ReadWriteOnce` with several replicas on different nodes**, leaving Pods stuck in `ContainerCreating`.
- **Reclaim policy `Delete` on important data**, and deleting the PVC by mistake.
- **No backups because "it's on a persistent volume".**

## Try it

1. A Deployment with 3 replicas mounts one ReadWriteOnce PVC. Two Pods are stuck. Why, and what are the options?
2. Why does a StatefulSet use `volumeClaimTemplates` instead of one shared PVC?

Possible answers: 1. An RWO volume attaches to one node only, so Pods on other nodes can't mount it. Options: use one replica (with `Recreate`), use ReadWriteMany shared storage, store files in object storage instead, or use a StatefulSet if each replica should have its own disk. 2. Each replica needs its own disk with its own data (for example a database replica); the template creates one PVC per Pod that stays bound to that Pod's identity.

## Summary

- Container filesystems are temporary; PVCs request durable storage, StorageClasses provision it through CSI drivers.
- Mind access modes and reclaim policies; back up regardless.
- StatefulSets give stable names, DNS and per-replica volumes; operators run real databases; managed databases are often best.

## Key terms

- **PersistentVolume / PersistentVolumeClaim:** A piece of storage / a request for storage.
- **StorageClass:** A description of how to provision storage dynamically.
- **CSI driver:** A plugin connecting Kubernetes to a storage system.
- **Access mode:** How a volume may be mounted (RWO, RWX, ROX, RWOP).
- **StatefulSet:** A controller for Pods with stable identity and storage.
- **Headless Service:** A Service without a cluster IP, returning Pod addresses in DNS.
- **Operator:** A controller that automates running a specific application.
