---
title: Deployment strategies
module: 4
position: 2
minutes: 35
objectives:
  - Compare recreate, rolling, blue-green and canary deployments
  - Run canary releases with automated analysis
  - Separate deployment from release with feature flags
  - Choose a strategy for a given service and risk
skills: [continuous-delivery]
sources:
  - title: "Martin Fowler: BlueGreenDeployment"
    url: https://martinfowler.com/bliki/BlueGreenDeployment.html
  - title: "Martin Fowler: Feature Toggles"
    url: https://martinfowler.com/articles/feature-toggles.html
  - title: "Argo Rollouts documentation"
    url: https://argo-rollouts.readthedocs.io/en/stable/
  - title: "OpenFeature"
    url: https://openfeature.dev/
---

## Why this matters

Even with good tests, some bugs only appear with real traffic. The deployment strategy decides how many users a bad version can hurt and how fast you can undo it. The best teams make deployments so safe and routine that nobody is afraid to deploy on a Tuesday afternoon (or, ideally, any time).

## The strategies

| Strategy | How | Downtime | Rollback | Cost / complexity |
| --- | --- | --- | --- | --- |
| **Recreate** | Stop old, start new | Yes | Redeploy old | Lowest |
| **Rolling** | Replace instances a few at a time | No | Roll forward/back gradually | Low (default in Kubernetes) |
| **Blue-green** | Run the new version (green) beside the old (blue); switch traffic at once | No | Switch back instantly | Double capacity during deploy |
| **Canary** | Send a small share of traffic (1%, 10%, 50%) to the new version, watch metrics, then increase | No | Shift traffic back quickly; few users affected | Needs traffic splitting and good metrics |
| **Shadow (mirroring)** | Copy real traffic to the new version, discard its responses | No | Not needed | Must avoid side effects (no double payments) |

```text
blue-green:  LB ──100%──► blue v1        LB ──100%──► green v2   (switch)    LB ──100%──► blue v1 (instant rollback)
                          green v2 (ready)                  blue v1 (kept)
canary:      LB ──95%──► v1   ──5%──► v2   … metrics OK … 25% … 50% … 100%
```

## Canary with automated analysis

A canary is only as good as the checks deciding whether to continue. Compare the canary with the stable version on **error rate, latency, and key business metrics** (checkouts, sign-ins), and stop automatically if they get worse.

Tools: **Argo Rollouts** and **Flagger** (Kubernetes, with Prometheus analysis), service meshes and Gateway API weights, cloud deploy services (AWS CodeDeploy, Google Cloud Deploy), and platforms like Spinnaker.

```yaml
# Argo Rollouts: a canary with metric checks
apiVersion: argoproj.io/v1alpha1
kind: Rollout
metadata:
  name: shop-api
spec:
  replicas: 10
  strategy:
    canary:
      steps:
        - setWeight: 10
        - pause: { duration: 5m }
        - analysis:
            templates: [{ templateName: error-rate-below-1pct }]
        - setWeight: 50
        - pause: { duration: 10m }
        - analysis:
            templates: [{ templateName: error-rate-below-1pct }]
  selector:
    matchLabels: { app: shop-api }
  template:
    metadata:
      labels: { app: shop-api }
    spec:
      containers:
        - name: api
          image: ghcr.io/mati-tech/shop-api:3f9c2a1
```

If the analysis fails, the rollout aborts and traffic returns to the stable version.

## Feature flags: deploy ≠ release

**Deploying** puts new code on servers; **releasing** turns a feature on for users. Feature flags separate them:

```python
if flags.is_enabled("new-checkout", user=current_user):
    return new_checkout(cart)
return old_checkout(cart)
```

- Merge unfinished work to `main` safely (trunk-based development).
- Release to staff first, then 5% of users, then everyone; turn off instantly if problems appear (a **kill switch**), without a deployment.
- Target by country, plan, device or beta group; run A/B experiments.

Use a flag service (LaunchDarkly, Unleash, Flagsmith, ConfigCat, GrowthBook) or **OpenFeature** as a vendor-neutral API. **Remove old flags**: each one is a branch in the code; give flags owners and expiry dates.

## Choosing

- Internal tool, low traffic, short downtime acceptable → rolling (or even recreate).
- Typical web service on Kubernetes → rolling with readiness probes, plus feature flags for risky features.
- High-risk, high-traffic service (payments, login) → canary with automated analysis, or blue-green for instant rollback.
- Big UI or behaviour change → feature flag rollout regardless of deployment strategy.

Whatever the strategy, the application must tolerate **two versions running at once** (old and new serving traffic simultaneously): compatible APIs, message formats and database schemas (next lesson).

## Common mistakes

- **Canaries without metrics**, so nobody notices the canary failing.
- **Blue-green with an incompatible database change**, so switching back breaks.
- **Feature flags that are never removed.**
- **Shadow traffic causing real side effects** (emails, charges).

## Try it

1. Choose a strategy for (a) the national exam results portal on results day; (b) an internal HR form; (c) a new recommendation algorithm on an e-commerce site.
2. A canary at 10% shows the same error rate but checkout conversions dropped by 30%. What should happen?

Possible answers: 1. (a) Deploy well before results day; blue-green or a canary with strict automated checks, and freeze risky changes on the day; (b) rolling (or recreate in a quiet hour); (c) deploy normally, release behind a feature flag to a small percentage as an A/B experiment, measuring conversions. 2. Abort and roll back: business metrics are part of canary analysis because many bugs (a broken button, a wrong price) don't produce errors; investigate before retrying.

## Summary

- Recreate, rolling, blue-green, canary and shadow trade cost and complexity for safety and rollback speed.
- Canaries need automated comparison of errors, latency and business metrics.
- Feature flags separate deploy from release, enable gradual rollouts and kill switches; remove old flags.
- All strategies require two versions to run side by side compatibly.

## Key terms

- **Rolling deployment:** Gradually replacing instances.
- **Blue-green deployment:** Switching traffic between two complete environments.
- **Canary release:** Sending a small share of traffic to a new version first.
- **Feature flag:** A runtime switch that turns behaviour on or off.
- **Kill switch:** A flag that disables a feature immediately.
- **Progressive delivery:** Gradual rollouts with automated checks.
