---
title: "Case study: a messaging system"
module: 6
position: 2
minutes: 35
objectives:
  - Design real-time message delivery with persistent connections
  - Store messages and deliver them reliably, in order, to offline users
  - Handle group fan-out, presence and push notifications at scale
skills: [system-design-fundamentals, distributed-systems-reliability, scalable-data-design]
sources:
  - title: "Discord engineering: How Discord stores trillions of messages"
    url: https://discord.com/blog/how-discord-stores-trillions-of-messages
  - title: "Slack engineering: Real-time messaging"
    url: https://slack.engineering/real-time-messaging/
  - title: "Firebase Cloud Messaging documentation"
    url: https://firebase.google.com/docs/cloud-messaging
---

## Why this matters

Chat looks simple and is famously hard at scale: millions of open connections, messages that must arrive once and in order, users who are offline half the time, groups with thousands of members, and expectations of instant delivery. Designing it exercises nearly every topic in this course.

## 1. Requirements

**Functional:** one-to-one and group chats (up to 1,000 members); send text and images; delivery and read receipts; online presence; history on all devices; push notifications when the app is closed.

**Non-functional:** 20 million daily active users; delivery to online recipients within about 200 ms; no message lost once the sender sees "sent"; per-conversation ordering; history kept indefinitely; end-to-end encryption desirable (state it as a choice).

## 2. Estimates

20 M DAU × 40 messages = 800 M messages/day ≈ 9,300/s average, ~30,000/s peak. At ~200 bytes (plus metadata), about 200 GB/day of message data, ~70 TB/year before replication. Perhaps 5–8 million concurrent connections at peak. Images go to object storage and the CDN; messages carry only links.

## 3. Components

```text
apps ◄══ WebSocket ══► gateway / connection servers (stateful, ~100k connections each)
                          │   ▲
                          ▼   │ deliver
                     chat service ──► message store (partitioned by conversation_id)
                          │
                          ├──► session registry (Redis: user → connection server)
                          ├──► fan-out via pub/sub or stream (Kafka/NATS) to connection servers
                          └──► push service ──► APNs / FCM for offline devices
media: app ─pre-signed URL─► object storage ─► CDN
```

## 4. Sending a message

1. The client sends `{client_msg_id, conversation_id, text}` over its WebSocket. The `client_msg_id` makes retries **idempotent**.
2. The chat service checks membership, assigns a **per-conversation sequence number** (monotonic within the conversation), and writes the message to the store. Only after the write does it **acknowledge** to the sender ("sent ✓"). This is the durability promise.
3. It looks up recipients' connection servers in the session registry and publishes the message to them; online recipients get it in milliseconds ("delivered ✓✓" after their client acknowledges).
4. Offline recipients get a **push notification**; when their app connects it asks for messages **after the last sequence number it has**, so nothing is missed and order is preserved.

Ordering per conversation via sequence numbers (not timestamps from devices, whose clocks disagree); clients sort and detect gaps.

## 5. Storage

Access pattern: "latest N messages of conversation X", "messages after sequence S". A wide-column store (Cassandra, ScyllaDB) partitioned by `conversation_id` (with time buckets so huge conversations don't make giant partitions) and clustered by sequence number fits well and scales writes horizontally; Discord moved from Cassandra to ScyllaDB for this. PostgreSQL partitioned by conversation works for smaller scale. User profiles, contacts and group membership live in a relational database.

## 6. Groups and fan-out

For a group of 1,000, one message becomes up to 1,000 deliveries:

- **Fan-out on read** for storage: store the message **once** per conversation; members read it from the conversation.
- **Fan-out on delivery** for online members: publish once to the conversation's channel; each connection server delivers to its local members.
- Very large channels (100k+ members) need special handling: deliver only to active viewers, notify others lazily.

## 7. Presence and receipts

Presence ("online", "last seen") changes constantly; keep it in memory (Redis with TTL heartbeats every ~30 s), publish changes only to contacts currently viewing, and accept slight staleness. Read receipts are small messages through the same pipeline, batched.

## 8. Failures and scale

- **Connection server dies:** clients reconnect (with jittered backoff!) to another server, re-register, and fetch messages after their last sequence number; nothing is lost because messages were stored before delivery.
- **Deploys:** drain connection servers gradually to avoid millions of simultaneous reconnects.
- **Hot conversations:** rate-limit senders, batch deliveries.
- **Multi-region:** users connect to the nearest region; conversations have a home region that orders their messages.

## 9. Security and privacy

TLS for transport; **end-to-end encryption** (the Signal protocol, used by WhatsApp and Signal) means servers can't read messages, which also limits server-side features like search and spam filtering: a product trade-off to state explicitly. Abuse reporting, rate limits on new accounts, and blocking are part of the design.

## Common mistakes

- **Acknowledging before storing**, so "sent" messages can vanish.
- **Ordering by device timestamps.**
- **Storing a copy per recipient** for large groups.
- **Reconnect storms** after a deploy or outage.

## Try it

1. A user's phone was offline for 3 days. How does it get every message in order when it reconnects?
2. Why does each message carry a client-generated ID?

Possible answers: 1. For each conversation, the app sends the last sequence number it has; the server returns all later messages from the store, in sequence order (paged); push notifications told the user messages were waiting meanwhile. 2. So the server can recognise retries of the same message (after a network drop before the acknowledgement) and store it only once; it also lets the client match the server's acknowledgement to its pending message.

## Summary

- Persistent connections through stateful connection servers, a session registry and pub/sub for delivery; push notifications for offline devices.
- Store before acknowledging; per-conversation sequence numbers for ordering and gap-filling; client IDs for idempotent retries.
- Partition messages by conversation (with time buckets); fan out on delivery, not on storage.
- Handle presence cheaply, reconnects gracefully and state the end-to-end encryption trade-off.

## Key terms

- **Connection server:** A server holding many persistent client connections.
- **Session registry:** A lookup of which server holds each user's connection.
- **Fan-out:** Delivering one message to many recipients.
- **Sequence number:** A monotonic number ordering messages within a conversation.
- **Push notification:** A message delivered by Apple or Google services to a closed app.
- **End-to-end encryption:** Only the communicating devices can read messages.
