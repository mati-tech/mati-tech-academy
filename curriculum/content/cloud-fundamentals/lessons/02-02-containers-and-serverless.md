---
title: Containers and serverless
module: 2
position: 2
minutes: 25
objectives:
  - Compare VMs, managed containers and serverless functions
  - Describe how a function is triggered, billed and limited
  - Write a minimal serverless function handler
  - Choose a compute option for a workload
skills: [cloud-compute-storage]
sources:
  - title: "AWS Lambda Developer Guide: What is AWS Lambda?"
    url: https://docs.aws.amazon.com/lambda/latest/dg/welcome.html
  - title: "AWS: Amazon ECS on AWS Fargate"
    url: https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html
  - title: "Google Cloud Run documentation"
    url: https://cloud.google.com/run/docs
---

## Why this matters

A VM gives full control but also full responsibility: patching, scaling, monitoring the OS. Often you just want your code to run. **Managed containers** and **serverless functions** hand more of that work to the provider. Knowing when each fits saves time and money, and is a core cloud design decision.

## Three ways to run code

| | Virtual machines | Managed containers | Serverless functions |
| --- | --- | --- | --- |
| You provide | An OS image and everything on it | A container image | Code (a function) |
| Examples | EC2, Azure VMs, Compute Engine | AWS Fargate (ECS), Google Cloud Run, Azure Container Apps, Kubernetes services | AWS Lambda, Azure Functions, Google Cloud Functions |
| Scaling | You configure it | Automatic or configured | Automatic per request or event |
| Billing | Per second/hour while running | Per resources while running (Cloud Run can scale to zero) | Per request and execution time; zero when idle |
| Good for | Full control, legacy apps, special software | Web apps and APIs in containers, steady services | Event-driven tasks, spiky or low traffic, glue code |

## Managed containers

If you built an image in the Docker course, a managed container service runs it without servers to manage: you specify the image, CPU, memory, port, environment variables and the number of copies, and the platform runs, restarts and scales them, usually behind a load balancer. Google Cloud Run and similar services can even **scale to zero** when nobody calls the app.

## Serverless functions

A **function** runs in response to an **event**: an HTTP request, a file uploaded to storage, a message in a queue, a schedule. A minimal AWS Lambda handler in Python:

```python
import json

def lambda_handler(event, context):
    name = (event.get("queryStringParameters") or {}).get("name", "world")
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"message": f"Hello, {name}!"}),
    }
```

Behind an HTTP endpoint (a Lambda function URL or API Gateway), a request to `?name=Mati` returns `{"message": "Hello, Mati!"}`.

Things to know:

- **Stateless:** each invocation may run in a fresh environment; keep state in databases or storage.
- **Limits:** a maximum run time (15 minutes for Lambda), memory limits and package size limits.
- **Cold starts:** the first request after idle time is slower while the environment starts.
- **Permissions:** each function runs with a role (lesson 5.1); give it only what it needs.
- **Cost:** very cheap at low or spiky traffic; at constant high traffic, containers or VMs can be cheaper.

## Choosing

- An API with steady traffic, already in Docker → managed containers.
- Resize every image uploaded to storage → a function triggered by the upload.
- A nightly report → a scheduled function (or a scheduled container job if it runs long).
- Commercial software that needs a specific OS setup → a VM.
- Want to avoid lock-in → containers move between providers more easily than function code tied to one provider's events.

## Common mistakes

- **Long-running jobs in functions** that hit the time limit.
- **Storing state in the function's memory or local disk** and losing it.
- **Giving functions admin permissions** "to make it work".
- **Ignoring cold starts** for latency-sensitive endpoints.

## Try it

Choose VM, managed container or function for each, and explain:

1. A chatbot webhook called a few hundred times a day.
2. A video transcoding job that takes 40 minutes per file.
3. A company website in a Docker image with steady traffic.

Possible answers: 1. Function: low, spiky traffic and short work; you pay almost nothing when idle. 2. Not a function (15-minute limit); a container job or VM, possibly started by an event. 3. Managed container service: runs the existing image, scales and restarts without server management.

## Summary

- VMs give control; managed containers run images without servers; functions run code per event.
- Functions are stateless, time-limited, billed per use and can cold-start.
- Choose by traffic pattern, run time, control needed and portability.

## Key terms

- **Serverless:** Running code without managing servers, billed per use.
- **Function as a Service (FaaS):** Running individual functions in response to events.
- **Event trigger:** Something that starts a function, such as an HTTP request or file upload.
- **Cold start:** The extra delay when a new function environment starts.
- **Scale to zero:** Running no instances (and paying nothing for compute) when there are no requests.
