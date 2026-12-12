---
title: Requirements and estimation
module: 1
position: 2
minutes: 35
objectives:
  - Write clear functional and non-functional requirements and scope
  - Estimate requests per second, peak load, storage and bandwidth
  - Use latency numbers to reason about designs
skills: [system-design-fundamentals]
sources:
  - title: "Jeff Dean: Latency numbers every programmer should know (via Colin Scott's interactive version)"
    url: https://colin-scott.github.io/personal_website/research/interactive_latency.html
  - title: "The System Design Primer: Back-of-the-envelope calculations"
    url: https://github.com/donnemartin/system-design-primer#appendix
---

## Why this matters

"Build a photo-sharing app" can mean a weekend project or Instagram. Requirements and rough numbers tell you which. A 10-minute estimate often changes the whole design: 50 requests per second fits on one server; 500,000 needs a very different architecture.

## Requirements

Ask questions until you can write:

**Functional (the main use cases, 3–5):**
- Users upload photos (up to 10 MB) with a caption.
- Users follow other users and see a feed of their photos, newest first.
- Users like and comment.

**Non-functional:**
- 20 million monthly active users, 5 million daily active.
- Feed loads in under 500 ms at p95.
- Photos must never be lost (durability); feed can be a few seconds stale (eventual consistency is fine).
- 99.9% availability.

**Out of scope:** messaging, video, ads, search (for now).

The non-functional ones drive the architecture; always state the consistency and durability needs explicitly.

## Estimating

Use round numbers and powers of ten; precision doesn't matter, the order of magnitude does. Useful facts: 1 day ≈ 86,400 s ≈ 10⁵ s; peak traffic is often 2–5× the average.

```python
DAY = 86_400

dau = 5_000_000
uploads_per_user_per_day = 0.2          # 1 photo every 5 days
feed_views_per_user_per_day = 10
photo_size_mb = 2                       # after compression; we also store 3 thumbnails ≈ 0.3 MB
peak_factor = 3

uploads_per_s = dau * uploads_per_user_per_day / DAY
feed_reads_per_s = dau * feed_views_per_user_per_day / DAY
print(f"uploads:    {uploads_per_s:7.0f}/s average, {uploads_per_s * peak_factor:7.0f}/s peak")
print(f"feed reads: {feed_reads_per_s:7.0f}/s average, {feed_reads_per_s * peak_factor:7.0f}/s peak")
print(f"read:write ratio about {feed_reads_per_s / uploads_per_s:.0f}:1")

storage_per_day_tb = dau * uploads_per_user_per_day * (photo_size_mb + 0.3) / 1_000_000
print(f"new photo storage: {storage_per_day_tb:.1f} TB/day, {storage_per_day_tb * 365:.0f} TB/year (before replication)")

photos_per_feed, thumb_mb = 20, 0.1
egress_gbps = feed_reads_per_s * peak_factor * photos_per_feed * thumb_mb * 8 / 1000
print(f"peak bandwidth for feed thumbnails: about {egress_gbps:.0f} Gbit/s → a CDN is needed")
```

```text
uploads:         12/s average,      35/s peak
feed reads:     579/s average,    1736/s peak
read:write ratio about 50:1
new photo storage: 2.3 TB/day, 839 TB/year (before replication)
peak bandwidth for feed thumbnails: about 28 Gbit/s → a CDN is needed
```

What the numbers tell us:

- Writes are modest; **reads dominate** (50:1), so the design should optimise reads: caching, precomputed feeds, a CDN.
- Hundreds of terabytes a year of photos: store files in **object storage** (S3-compatible), not in the database.
- Tens of gigabits per second of images: only a **CDN** serves that sensibly.

## Latency numbers to know

| Operation | Approximate time |
| --- | --- |
| Read from memory (L1 to RAM) | 1–100 ns |
| Read 1 MB sequentially from memory | ~10 µs |
| Read from an NVMe SSD (random) | ~20–100 µs |
| Round trip within a data centre | ~0.5 ms |
| Redis/memcached lookup over the network | ~0.5–1 ms |
| Simple indexed database query | ~1–5 ms |
| Read 1 MB from SSD | ~0.2–1 ms |
| Round trip Europe ↔ US | ~80–100 ms |
| Round trip Moscow ↔ Kabul or similar distances | ~70–150 ms |

Consequences: memory is far faster than disk, disk faster than the network across continents; a page that makes 30 sequential database calls already costs 30–150 ms; putting servers near users matters.

## Common mistakes

- **Endless clarifying** without writing anything down, or **no clarifying** at all.
- **False precision** ("4,629.6 requests per second"); round numbers are enough.
- **Forgetting peaks** and growth.
- **Storing large files in the database.**

## Try it

1. A messaging app has 2 million daily active users who each send 40 messages a day. Estimate average and peak messages per second (peak factor 3).
2. Each message averages 200 bytes, kept for 5 years. How much storage is that (ignore replication)?

Possible answers: 1. 2,000,000 × 40 / 86,400 ≈ 926 per second on average, about 2,800 per second at peak. 2. 80 million messages/day × 200 B = 16 GB/day; × 365 × 5 ≈ 29 TB over 5 years (more with indexes and replicas, but well within a sharded database's reach).

## Summary

- Write functional requirements, non-functional requirements (scale, latency, availability, consistency, durability) and scope.
- Estimate requests per second (average and peak), read/write ratio, storage and bandwidth with round numbers.
- Let the numbers drive the design; know rough latencies of memory, disk and networks.

## Key terms

- **Back-of-the-envelope estimate:** A quick, rough calculation to find the order of magnitude.
- **Daily active users (DAU):** Users active on a given day.
- **Read/write ratio:** How many reads there are per write.
- **Peak factor:** How much busier the busiest period is than the average.
- **Object storage:** Scalable storage for files, such as Amazon S3.
