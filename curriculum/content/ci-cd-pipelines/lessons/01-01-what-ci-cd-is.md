---
title: What CI/CD is
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain continuous integration, continuous delivery and continuous deployment
  - Describe how CI/CD improves both speed and stability
  - Name the four DORA metrics
skills: [ci-pipelines, continuous-delivery]
sources:
  - title: "Martin Fowler: Continuous Integration"
    url: https://martinfowler.com/articles/continuousIntegration.html
  - title: "Continuous Delivery (Jez Humble)"
    url: https://continuousdelivery.com/
  - title: "DORA: Four keys / software delivery performance"
    url: https://dora.dev/guides/dora-metrics-four-keys/
---

## Why this matters

Imagine a team that merges everyone's work once a month, tests it by hand for a week, and deploys on a Saturday night with a 40-step checklist. Releases are scary, bugs pile up, and fixing a typo takes a month to reach users. Teams with good CI/CD release many times a day, with fewer failures and faster recovery. Speed and stability turn out to go together.

## Continuous integration (CI)

Developers merge small changes into the main branch **frequently** (at least daily), and every change is **automatically built and tested**. If something breaks, the team knows within minutes, while the change is small and fresh in mind.

CI needs:

- One shared main branch, short-lived feature branches (or none).
- An automated build and test suite that runs on every push and pull request.
- A rule that a broken main branch is fixed (or reverted) **immediately**.

## Continuous delivery (CD)

Every change that passes the pipeline produces a **release candidate** that **could** be deployed to production at any time with the push of a button. Deployment is routine, automated and boring.

## Continuous deployment

Every change that passes the pipeline **is** deployed to production automatically, with no human approval. Requires excellent tests, monitoring and safe deployment strategies (canaries, feature flags, automatic rollback). Many teams practise continuous delivery to production with an approval, and continuous deployment to staging.

```text
commit ─► build ─► unit tests ─► scans ─► artifact ─► deploy staging ─► integration/e2e tests ─► [approve] ─► deploy production ─► verify
└────────── continuous integration ──────────┘
└──────────────────────────── continuous delivery (manual approval) / deployment (automatic) ────────────────────────────────┘
```

## Why it works

- **Small batches:** a 50-line change is easy to review, test, debug and roll back; a 5,000-line monthly release isn't.
- **Fast feedback:** problems found in minutes, not weeks.
- **Automation:** machines don't skip steps on Friday evening.
- **Repeatability:** the same artifact and process for every environment.
- **Less fear:** frequent practice makes releases routine.

## Measuring delivery: the DORA metrics

Years of research by the DORA team (DevOps Research and Assessment) identified four key measures:

| Metric | Question |
| --- | --- |
| **Deployment frequency** | How often do we deploy to production? |
| **Lead time for changes** | How long from commit to running in production? |
| **Change failure rate** | What share of deployments cause a failure needing a fix? |
| **Failed deployment recovery time** | How quickly do we recover from a failed deployment? |

High performers deploy on demand (many times a day), with lead times under a day, low failure rates and recovery within an hour. The first two measure **throughput**, the last two **stability**, and the best teams are good at both.

## Common mistakes

- **"CI" that runs only nightly**, or long-lived branches merged once a month.
- **Ignoring a red pipeline** ("it's just flaky").
- **Automating a bad manual process** without simplifying it.
- **Calling a manual 40-step release "CD" because one step is a script.**

## Try it

1. A team has feature branches that live for six weeks and a pipeline that runs only on the main branch. Is this continuous integration? What would you change?
2. Which DORA metric improves most directly if you split monthly releases into daily small ones?

Possible answers: 1. No: integration happens only every six weeks. Merge small changes to main at least daily (behind feature flags if unfinished), run the pipeline on every push and pull request, and fix a broken main immediately. 2. Deployment frequency and lead time for changes; change failure rate and recovery time usually improve too, because each change is smaller and easier to fix.

## Summary

- CI: frequent merges to main, each automatically built and tested, broken builds fixed immediately.
- Continuous delivery: every passing change is releasable at the push of a button; continuous deployment releases automatically.
- Small batches, fast feedback and automation improve speed and stability together.
- DORA metrics: deployment frequency, lead time, change failure rate, recovery time.

## Key terms

- **Continuous integration:** Integrating and automatically testing changes frequently.
- **Continuous delivery:** Keeping every change releasable, deploying by decision.
- **Continuous deployment:** Automatically deploying every passing change.
- **Pipeline:** The automated sequence of build, test and deploy steps.
- **DORA metrics:** Four measures of software delivery performance.
