---
title: Queues and event streams
module: 4
position: 2
minutes: 35
objectives:
  - Use message queues to decouple and smooth work
  - Compare queues (RabbitMQ, SQS) with logs/streams (Kafka)
  - Handle delivery guarantees, duplicates, ordering and poison messages
  - Design event-driven flows
skills: [distributed-systems-reliability]
sources:
  - title: "RabbitMQ documentation: Reliability guide"
    url: https://www.rabbitmq.com/docs/reliability
  - title: "Apache Kafka documentation: Introduction"
    url: https://kafka.apache.org/intro
  - title: "Amazon SQS: Dead-letter queues"
    url: https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html
---

## Why this matters

If the upload request waits for thumbnails, virus scanning, search indexing and three notifications, users wait seconds and a failure in any step fails the upload. Putting work on a **queue** lets the request return immediately while workers process the rest reliably, at their own pace, retrying failures. Queues and event streams are how large systems stay fast and resilient under spikes.

## What queues give you

- **Decoupling:** producers don't need consumers to be up or fast.
- **Load levelling:** a spike of 50,000 jobs is absorbed and processed at a steady rate.
- **Scaling:** add workers to drain the queue faster.
- **Retries** without the user waiting.

```text
API ──enqueue──► [ queue: resize-images ] ──► worker 1
                                          └─► worker 2   (scale by queue depth)
```

## Queues vs streams

| | Message queue (RabbitMQ, SQS, Redis queues) | Log / event stream (Kafka, Redpanda, Kinesis, Pulsar) |
| --- | --- | --- |
| Model | Messages are taken and deleted when processed | Append-only log; messages stay for a retention period |
| Consumers | Competing workers share the work | Many independent consumer groups each read everything |
| Replay | No | Yes: rewind and reprocess |
| Ordering | Usually best-effort (FIFO options exist) | Ordered within a partition |
| Typical use | Background jobs, tasks | Events shared by many services, analytics, change data capture |

Pub/sub (RabbitMQ exchanges, SNS, Google Pub/Sub, NATS) delivers each event to several subscribers.

## Delivery guarantees

- **At most once:** may lose messages (rarely acceptable).
- **At least once:** never loses, may **duplicate** (the common default). The consumer acknowledges only after processing; if it crashes first, the message is redelivered.
- **Exactly once:** possible within some systems (Kafka transactions), but end to end you usually get it as **at-least-once delivery + idempotent processing**.

Idempotent consumers:

```python
def handle(message):
    if processed_messages.exists(message.id):          # dedup table keyed by message ID
        return ack(message)
    with db.transaction():
        apply_business_change(message)
        processed_messages.insert(message.id)          # same transaction as the change
    ack(message)
```

Or design operations to be naturally idempotent ("set status to shipped" rather than "add 1").

## Ordering

Global ordering doesn't scale. Order what matters: in Kafka, use the entity ID (order ID, account ID) as the **message key** so all events for that entity go to the same partition, in order. Different entities are processed in parallel.

## When things go wrong

- **Retries with backoff** for transient errors.
- **Poison messages** (always fail) go to a **dead-letter queue** after N attempts, with an alert, so they don't block the queue forever.
- **Visibility timeout / acknowledgement deadline** must exceed processing time, or messages are redelivered while still being processed.
- Monitor **queue depth and age of the oldest message**; growing backlog means consumers are too slow or failing.
- Make the producer reliable too: use the **transactional outbox** (lesson 3.3) so database changes and events aren't lost between them.

## Event-driven design

Services publish **facts** about what happened (`OrderPlaced`, `PaymentCaptured`), and others react:

```text
order service ──OrderPlaced──► [stream] ──► payment service
                                        ├──► email service
                                        ├──► analytics
                                        └──► loyalty points
```

Benefits: adding a new consumer doesn't change the producer. Costs: harder to see the whole flow (use tracing and documented event schemas with a schema registry), eventual consistency, and versioning events carefully (add fields, don't rename).

## Common mistakes

- **Assuming exactly-once delivery** and charging twice on a duplicate.
- **No dead-letter queue**, so one bad message stops processing.
- **Acknowledging before processing**, losing messages on crashes.
- **Using a queue where the user needs an immediate answer** (for example "is my payment accepted?" may need a synchronous step).

## Try it

1. Users upload 10,000 documents at the start of term, each needing a 20-second virus scan and text extraction. Design the processing.
2. A consumer occasionally receives the same `PaymentCaptured` event twice and sends two receipts. Fix it.

Possible answers: 1. The upload API stores files in object storage and enqueues one job per document; a pool of workers (autoscaled on queue depth) scans and extracts, with retries and backoff, a dead-letter queue for failures, and status updates the user can see ("processing", "ready"). 2. Make the consumer idempotent: record processed event IDs (or receipt per payment ID with a unique constraint) in the same transaction as sending/recording the receipt, and skip duplicates.

## Summary

- Queues decouple producers and consumers, level load and enable retries; streams keep an ordered, replayable log for many consumers.
- Expect at-least-once delivery; make consumers idempotent; order by entity key.
- Use backoff, dead-letter queues, correct ack timing, backlog monitoring and the outbox pattern.
- Event-driven designs publish facts that many services consume; document and version events.

## Key terms

- **Message queue:** A buffer holding tasks until consumers process them.
- **Event stream / log:** An ordered, retained sequence of events.
- **Consumer group:** Consumers sharing the reading of a stream.
- **At-least-once delivery:** Messages are never lost but may repeat.
- **Dead-letter queue:** Where repeatedly failing messages are moved.
- **Backpressure:** Signalling producers to slow down when consumers can't keep up.
