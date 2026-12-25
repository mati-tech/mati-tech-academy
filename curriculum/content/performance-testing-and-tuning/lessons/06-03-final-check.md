---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Plan a performance test from a brief
  - Show the course outcomes in a final quiz
skills: [performance-testing, performance-diagnosis, performance-tuning-capacity]
sources:
  - title: "Brendan Gregg: Systems Performance (2nd ed.)"
    url: https://www.brendangregg.com/systems-performance-2nd-edition-book.html
  - title: "Google SRE workbook: Implementing SLOs"
    url: https://sre.google/workbook/implementing-slos/
---

## You've reached the end

You can now make systems fast and keep them fast: choose load, stress, spike and soak tests and write testable requirements; measure latency as percentiles and avoid coordinated omission; use Little's law and utilisation to predict queueing; design workload models with open or closed load; run tests while monitoring both sides; find the knee and usable capacity; profile code and read flame graphs; apply the USE method to hardware and software resources; fix N+1 queries and missing indexes; cache effectively and avoid stampedes; size pools, use async I/O, timeouts and backpressure; find leaks and tune GC and runtimes; catch regressions statistically in CI; plan capacity for peaks and failures; improve Core Web Vitals; tune a slow API end to end; and run SLOs, budgets and a performance culture.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Define requirements, measure percentiles, reason with queueing |
| 2. Load testing | Design, run and analyse load tests |
| 3. Finding bottlenecks | Profile, apply USE, fix database and I/O issues |
| 4. Tuning | Cache, size pools, tune memory and runtimes |
| 5. Performance in practice | Guard in CI, plan capacity, optimise the web front end |
| 6. Putting it together | Tune a real service and keep it fast with SLOs |

## Planning a performance test

For any brief, write down: the business question; requirements (metrics, percentiles, load, mix, errors, duration); workload model and data; open or closed model and profile (load, stress, spike, soak); environment and stubs; what to monitor on both sides; pass/fail thresholds; how results will be analysed and reported; and what happens next if it fails.

## Where to go next

- **Courses here:** Monitoring and Observability, System Design, Advanced Database Design and Performance, Parallel and High-Performance Computing, Kubernetes Fundamentals, CI/CD Pipelines, Software Testing Fundamentals.
- **Coming later:** Database administration with PostgreSQL.
- **Practice:** load test an open-source application you can run locally (for example a demo shop such as the OpenTelemetry Astronomy Shop demo), find its bottleneck and publish your analysis.
- **Reading:** *Systems Performance* (Brendan Gregg), *The Art of Capacity Planning* (John Allspaw), *Performance Modeling and Design of Computer Systems* (Mor Harchol-Balter), *High Performance Browser Networking* (Ilya Grigorik).

## Key terms

- **Percentile latency:** Latency below which a given share of requests fall.
- **Little's law:** Concurrency = throughput × latency.
- **Usable capacity:** Highest load meeting SLOs.
- **USE method:** Utilisation, saturation, errors.
- **Error budget:** Allowed share of requests missing the SLO.
