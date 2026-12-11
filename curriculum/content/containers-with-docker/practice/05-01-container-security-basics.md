---
title: Security review of a Dockerfile and Compose file
kind: homework
submit: text
points: 15
minutes: 60
---

## Task

A colleague asks you to review this setup before it goes to production:

```dockerfile
FROM node:latest
COPY . /app
WORKDIR /app
ENV JWT_SECRET=dev-secret-123
RUN npm install
RUN apt-get update
RUN apt-get install -y curl vim
EXPOSE 3000
CMD npm start
```

```yaml
services:
  web:
    build: .
    privileged: true
    ports:
      - "3000:3000"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
  db:
    image: mongo
    ports:
      - "27017:27017"
```

1. Find **at least eight** problems (security, reliability or efficiency). For each, explain the risk in one sentence.
2. Write improved versions of both files. Assume the app needs Node 22, the secret must be provided at run time, the database must keep its data, and nothing except the web app should be reachable from outside.
3. Name the tool and command you'd use to check the final image for known vulnerabilities, and how often you'd rerun it.

## What to hand in

Your list of problems, the two improved files and your answer to step 3.

## How it's graded

| Criterion | Points |
| --- | --- |
| At least eight valid problems with clear risks | 6 |
| Improved Dockerfile (pinned slim base, cache order with npm ci, no secret, one RUN for apt or none, non-root, exec form) | 4 |
| Improved Compose file (no privileged, no socket, DB pinned with volume and not published) | 3 |
| Sensible scanning answer | 2 |
