---
title: Replication and partitioning
module: 3
position: 2
minutes: 35
objectives:
  - Scale reads and availability with leader-follower replication
  - Handle replication lag and failover
  - Split data across nodes with range, hash and consistent hashing
  - Avoid hot spots and plan resharding
skills: [scalable-data-design]
sources:
  - title: "Martin Kleppmann: Designing Data-Intensive Applications, chapters 5 and 6"
    url: https://dataintensive.net/
  - title: "PostgreSQL documentation: High availability, load balancing and replication"
    url: https://www.postgresql.org/docs/current/high-availability.html
  - title: "Karger et al.: Consistent Hashing and Random Trees (1997)"
    url: https://dl.acm.org/doi/10.1145/258533.258660
---

## Why this matters

One database server eventually runs out of something: read capacity, write capacity, disk, or simply the risk of being a single point of failure. **Replication** copies the data to more servers; **partitioning (sharding)** splits it so each server holds part. Most large systems use both.

## Replication

**Leader-follower (primary-replica):** writes go to the leader, which streams changes to followers; reads can go to followers.

```text
            writes
app ───────────────► leader ──► follower 1 (reads, standby in another zone)
  └── reads ─────────────────► follower 2 (reads)
```

- Scales **reads** and provides **failover**: if the leader dies, a follower is promoted (managed databases and tools like Patroni automate this).
- **Synchronous** replication waits for a follower to confirm each write (no data loss on failover, slower writes); **asynchronous** doesn't wait (faster, but recent writes can be lost). A common setup is one synchronous standby and other asynchronous replicas.
- **Replication lag:** followers can be behind by milliseconds or seconds. A user who just updated their profile may read the old version from a replica. Fixes: **read-your-own-writes** (read from the leader for a short time after the user writes, or for that user's own data), or session stickiness to the leader for critical reads.
- **Multi-leader** and **leaderless** (Cassandra, DynamoDB-style quorums) replication allow writes in several places, useful across regions, but conflicts must be resolved (last write wins, version vectors, CRDTs).

## Partitioning (sharding)

When writes or data size exceed one leader, split the data by a **partition key**:

- **Range partitioning:** by ranges (dates, alphabet). Good for range queries; risk of hot spots (all of today's writes hit one partition).
- **Hash partitioning:** `hash(key) mod N`. Spreads load evenly, but range queries span all partitions, and **changing N moves almost every key**.
- **Consistent hashing:** nodes and keys are placed on a ring; a key belongs to the next node clockwise. Adding a node moves only about 1/N of the keys. **Virtual nodes** (many points per server) even out the load.

```python
import bisect, hashlib

def h(value):
    return int(hashlib.md5(value.encode()).hexdigest(), 16)

class Ring:
    def __init__(self, nodes, vnodes=100):
        self.points = sorted((h(f"{node}#{i}"), node) for node in nodes for i in range(vnodes))
        self.hashes = [p for p, _ in self.points]
    def node_for(self, key):
        i = bisect.bisect(self.hashes, h(key)) % len(self.points)
        return self.points[i][1]

keys = [f"user:{i}" for i in range(100_000)]

ring3 = Ring(["db1", "db2", "db3"])
ring4 = Ring(["db1", "db2", "db3", "db4"])
moved_ring = sum(ring3.node_for(k) != ring4.node_for(k) for k in keys)

moved_mod = sum(h(k) % 3 != h(k) % 4 for k in keys)

print(f"adding a 4th node with consistent hashing moves {moved_ring / len(keys):.0%} of keys")
print(f"adding a 4th node with hash mod N moves          {moved_mod / len(keys):.0%} of keys")
counts = {n: 0 for n in ["db1", "db2", "db3", "db4"]}
for k in keys:
    counts[ring4.node_for(k)] += 1
print("keys per node after adding db4:", {n: f"{c / len(keys):.0%}" for n, c in counts.items()})
```

```text
adding a 4th node with consistent hashing moves 22% of keys
adding a 4th node with hash mod N moves          75% of keys
keys per node after adding db4: {'db1': '24%', 'db2': '24%', 'db3': '31%', 'db4': '22%'}
```

Consistent hashing is used by DynamoDB, Cassandra, many caches and load balancers.

## Choosing a partition key

- It should spread **load and data evenly** and keep data that's queried together on the **same shard** (for example `tenant_id` for a multi-tenant SaaS, `user_id` for a social app).
- Watch for **hot keys**: a celebrity's posts, a huge customer. Split them further (key + suffix), cache them, or give them dedicated capacity.
- Queries without the partition key become **scatter-gather** across all shards: slow. Secondary indexes in sharded systems are either local (query every shard) or global (extra writes).
- **Cross-shard transactions** are hard; design so most operations stay within one shard.

## Practical path

1. Optimise queries and indexes; scale the server up.
2. Add read replicas and a cache.
3. **Partition tables** inside one database (PostgreSQL declarative partitioning by time) for manageability.
4. Move large, independent data sets (logs, events) to other stores.
5. Shard only when necessary: application-level sharding, Citus for PostgreSQL, Vitess for MySQL, or a distributed database (CockroachDB, YugabyteDB, Spanner, DynamoDB).

## Common mistakes

- **Reading your own write from a lagging replica** and showing users old data.
- **Asynchronous-only replication** for data that must never be lost.
- **`hash mod N` sharding**, making every resize a full data migration.
- **A partition key with hot values**, such as country or date.

## Try it

1. Users complain that after changing their display name, the old name shows for a few seconds. Explain and fix.
2. A multi-tenant school management SaaS has 2,000 schools; one has 80,000 students, most have 500. Suggest a partition key and how to handle the big school.

Possible answers: 1. Reads go to an asynchronous replica that hasn't received the change yet (replication lag). Read the user's own profile from the leader (or for a few seconds after they write), or return the updated value from the write response. 2. Partition by `school_id` so each school's data and queries stay on one shard; place the large school on its own shard (or give it dedicated capacity), and monitor shard sizes for future rebalancing.

## Summary

- Replication copies data for read scaling and failover; choose synchronous or asynchronous per durability needs; handle replication lag.
- Partitioning splits data by key: range (range queries, hot spots), hash (even, costly resizing), consistent hashing (minimal movement).
- Choose partition keys that spread load and keep related data together; avoid hot keys and cross-shard work.
- Shard only after cheaper steps.

## Key terms

- **Leader / follower:** The node that accepts writes / nodes that copy it.
- **Replication lag:** The delay before a follower reflects a write.
- **Failover:** Promoting a follower when the leader fails.
- **Sharding:** Splitting data across database nodes.
- **Consistent hashing:** A placement scheme that moves few keys when nodes change.
- **Hot spot:** A partition receiving disproportionate load.
