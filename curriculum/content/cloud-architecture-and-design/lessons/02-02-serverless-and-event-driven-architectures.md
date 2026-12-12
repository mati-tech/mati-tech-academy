---
title: Serverless and event-driven architectures
module: 2
position: 2
minutes: 35
objectives:
  - Design systems with functions, queues, event buses and workflows
  - Handle cold starts, limits, retries and idempotency in serverless designs
  - Orchestrate multi-step processes with workflow services
skills: [cloud-solution-architecture]
sources:
  - title: "AWS: Serverless Land patterns"
    url: https://serverlessland.com/patterns
  - title: "AWS Lambda: Best practices"
    url: https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html
  - title: "Azure Architecture Center: Event-driven architecture style"
    url: https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/event-driven
---

## Why this matters

Serverless architectures let small teams build systems that scale from zero to thousands of requests without managing servers, paying only for what's used. Done well, they're cheap and robust; done badly, they become a tangle of functions calling functions, with surprise bills and invisible failures. The key is thinking in **events**.

## Building blocks

| Need | AWS | Azure | Google Cloud |
| --- | --- | --- | --- |
| Run code on events | Lambda | Functions | Cloud Run functions |
| HTTP entry point | API Gateway, Lambda function URLs | API Management, Functions HTTP | API Gateway, Cloud Run |
| Queue | SQS | Service Bus queues, Storage queues | Pub/Sub (pull), Cloud Tasks |
| Pub/sub and event routing | SNS, EventBridge | Event Grid, Service Bus topics | Pub/Sub, Eventarc |
| Streams | Kinesis, MSK | Event Hubs | Pub/Sub, Managed Kafka |
| Workflows | Step Functions | Durable Functions, Logic Apps | Workflows |
| Data | DynamoDB, Aurora Serverless, S3 | Cosmos DB, Azure SQL serverless, Blob | Firestore, Cloud SQL, Cloud Storage |

## Patterns

**Storage event processing:**

```text
upload ─► S3 bucket ──event──► Lambda: scan + thumbnail ─► S3 (thumbnails) + DynamoDB (metadata)
                                  └─ failures ─► dead-letter queue ─► alarm
```

**Queue-based load levelling:** an API puts work on SQS; a function processes messages in batches at a controlled concurrency, protecting a database from spikes.

**Event bus fan-out:** services publish events (`OrderPlaced`) to EventBridge; rules route them to the services that care (email, analytics, loyalty). Producers don't know consumers.

**Workflow orchestration:** a Step Functions state machine coordinates a multi-step process with retries, timeouts, branching, waiting for human approval and compensation (saga):

```json
{
  "StartAt": "ReserveStock",
  "States": {
    "ReserveStock": { "Type": "Task", "Resource": "arn:aws:states:::lambda:invoke",
                      "Parameters": { "FunctionName": "reserve-stock", "Payload.$": "$" },
                      "Retry": [{ "ErrorEquals": ["States.TaskFailed"], "MaxAttempts": 3, "BackoffRate": 2 }],
                      "Next": "ChargePayment" },
    "ChargePayment": { "Type": "Task", "Resource": "arn:aws:states:::lambda:invoke",
                       "Parameters": { "FunctionName": "charge-payment", "Payload.$": "$" },
                       "Catch": [{ "ErrorEquals": ["States.ALL"], "Next": "ReleaseStock" }],
                       "Next": "ConfirmOrder" },
    "ReleaseStock": { "Type": "Task", "Resource": "arn:aws:states:::lambda:invoke",
                      "Parameters": { "FunctionName": "release-stock", "Payload.$": "$" }, "Next": "Failed" },
    "ConfirmOrder": { "Type": "Task", "Resource": "arn:aws:states:::lambda:invoke",
                      "Parameters": { "FunctionName": "confirm-order", "Payload.$": "$" }, "End": true },
    "Failed": { "Type": "Fail", "Error": "PaymentFailed" }
  }
}
```

Prefer orchestration (a visible workflow) over long chains of functions invoking each other, which are hard to debug and retry.

## Designing for the serverless model

- **Idempotency:** event sources deliver **at least once**; functions may run twice for the same event. Use idempotency keys (Powertools for AWS Lambda has an idempotency utility) and conditional writes.
- **Retries and dead-letter queues:** configure retries, partial batch failure reporting for SQS, and a DLQ with an alarm for every asynchronous source.
- **Concurrency:** functions scale fast, which can overwhelm a relational database. Limit concurrency (reserved concurrency), use RDS Proxy or a queue in front.
- **Cold starts:** keep functions small, initialise clients outside the handler, choose fast runtimes; use provisioned concurrency or SnapStart for latency-critical paths, or a container platform with minimum instances.
- **Limits:** timeouts, payload sizes (Lambda ~6 MB synchronous), deployment package size, account concurrency quotas; know them before designing.
- **Observability:** structured logs with correlation IDs, tracing (X-Ray, OpenTelemetry), metrics on errors, throttles, DLQ depth and duration.
- **Cost:** cheap for spiky or low traffic; estimate at your expected volume and compare with containers.

## Common mistakes

- **Function chains** where one function calls another synchronously and waits.
- **No DLQ**, so failed events disappear.
- **Unbounded concurrency** taking down a database.
- **Assuming exactly-once delivery.**

## Try it

1. Design a serverless flow for students submitting assignments (PDF upload, plagiarism check that takes up to 10 minutes, email to the teacher when done).
2. Why use Step Functions instead of having function A call B, which calls C?

Possible answers: 1. Upload to S3 with a pre-signed URL → S3 event → EventBridge rule starts a Step Functions workflow: virus scan (Lambda) → plagiarism check (container task on Fargate or an asynchronous API with a wait-for-callback, since it can exceed Lambda time and should not block) → store results in DynamoDB → send email (SES); retries per step, a failure path that notifies the student, DLQ and alarms. 2. The workflow is visible and auditable, each step has its own retries and timeouts, failures trigger compensations, long waits don't cost compute, and steps don't pay for idle time waiting on each other.

## Summary

- Serverless building blocks: functions, API gateways, queues, event buses, streams, workflows and serverless data stores.
- Patterns: storage events, queue load levelling, event bus fan-out, workflow orchestration (sagas).
- Design for at-least-once delivery, retries and DLQs, concurrency limits, cold starts, service limits, observability and cost.

## Key terms

- **Event bus:** A service routing events from producers to consumers by rules.
- **Workflow orchestration:** A managed state machine coordinating multi-step processes.
- **Dead-letter queue:** Storage for events that couldn't be processed.
- **Reserved / provisioned concurrency:** Limits / pre-warmed capacity for functions.
- **Idempotency:** Producing the same result if processed more than once.
