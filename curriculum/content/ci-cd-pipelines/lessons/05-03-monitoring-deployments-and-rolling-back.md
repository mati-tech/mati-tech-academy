---
title: Monitoring deployments and rolling back
module: 5
position: 3
minutes: 30
objectives:
  - Verify deployments with smoke tests, health checks and metric comparisons
  - Roll back or roll forward quickly and safely
  - Measure DORA metrics from pipeline and incident data
skills: [continuous-delivery]
sources:
  - title: "Google SRE book: Release Engineering"
    url: https://sre.google/sre-book/release-engineering/
  - title: "DORA: Four keys metrics"
    url: https://dora.dev/guides/dora-metrics-four-keys/
  - title: "GitHub Docs: Viewing deployment history"
    url: https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-deployments/viewing-deployment-history
---

## Why this matters

A green pipeline means the code passed the tests you thought of. Whether the deployment actually works for users is only known **after** it's live. Teams that watch every deployment and can undo it in minutes deploy confidently; teams that can't, deploy rarely and suffer longer outages.

## Verifying a deployment

After each deployment, the pipeline (or deployment tool) should check:

1. **Health:** new instances become ready; no crash loops (`kubectl rollout status`, platform health checks).
2. **Smoke tests:** a few critical requests against the real environment (home page, login, a read API, a test purchase in sandbox mode).
3. **Metrics compared with before:** error rate, latency p95/p99, saturation, and key business metrics over the next 10–30 minutes; canary analysis does this automatically (lesson 4.2).
4. **Logs:** new error types.

Mark each deployment on dashboards (Grafana annotations from the pipeline) so people can connect changes in graphs to releases.

```yaml
      - name: Smoke test
        run: |
          for path in / /health /api/products?limit=1; do
            code=$(curl -s -o /dev/null -w "%{http_code}" "https://shop.example.com${path}")
            echo "${path} -> ${code}"
            test "$code" = "200"
          done
      - name: Annotate dashboards
        if: always()
        env:
          GRAFANA_TOKEN: ${{ secrets.GRAFANA_TOKEN }}
        run: |
          curl -s -X POST https://grafana.example.com/api/annotations \
            -H "Authorization: Bearer $GRAFANA_TOKEN" -H "Content-Type: application/json" \
            -d "{\"tags\":[\"deploy\",\"shop-api\"],\"text\":\"shop-api ${GITHUB_SHA::7} (${{ job.status }})\"}"
```

## Rolling back or forward

- **Rollback:** return to the previous known-good artifact. Fast and low-risk **if** the database schema is still compatible (expand and contract) and the artifact still exists (immutable tags). Make it one command or button: `kubectl rollout undo`, redeploy the previous digest, a Git revert with GitOps, or switch back in blue-green.
- **Roll forward:** fix the problem with a new change. Right when the fix is small and clear, or when rollback is impossible (a data change).
- **Feature flag off:** the fastest option when the problem is in a flagged feature.

Decide quickly: if users are hurt and the cause isn't obvious within minutes, **roll back first, investigate later**. Automate rollback where metrics are clear (canary analysis, health-check failures).

## Measuring DORA metrics

Your tools already have most of the data:

| Metric | Data |
| --- | --- |
| Deployment frequency | Successful production deployments (pipeline or deployment history) |
| Lead time for changes | Commit time → production deployment time for the commits it includes |
| Change failure rate | Deployments that caused an incident, rollback or hotfix ÷ all deployments |
| Failed deployment recovery time | Time from a failed deployment's detection to recovery |

```python
from datetime import datetime as dt
from statistics import median

deploys = [  # (deployed_at, oldest_commit_in_deploy, caused_failure, recovered_at)
    ("2026-03-02 10:05", "2026-03-01 16:40", False, None),
    ("2026-03-03 14:20", "2026-03-03 09:10", True,  "2026-03-03 14:52"),
    ("2026-03-04 11:00", "2026-03-03 15:30", False, None),
    ("2026-03-05 09:45", "2026-03-04 17:05", False, None),
    ("2026-03-05 16:30", "2026-03-05 13:00", False, None),
    ("2026-03-06 12:10", "2026-03-06 08:25", True,  "2026-03-06 13:40"),
]
t = lambda s: dt.strptime(s, "%Y-%m-%d %H:%M")
lead_hours = [(t(d) - t(c)).total_seconds() / 3600 for d, c, _, _ in deploys]
failures = [(d, r) for d, _, f, r in deploys if f]
recovery_min = [(t(r) - t(d)).total_seconds() / 60 for d, r in failures]

print(f"deployments: {len(deploys)} in 5 days ({len(deploys) / 5:.1f} per day)")
print(f"median lead time: {median(lead_hours):.1f} h")
print(f"change failure rate: {len(failures) / len(deploys):.0%}")
print(f"median recovery time: {median(recovery_min):.0f} min")
```

```text
deployments: 6 in 5 days (1.2 per day)
median lead time: 10.9 h
change failure rate: 33%
median recovery time: 61 min
```

Track trends per team over months; use them to find bottlenecks, never to rank individuals.

## Common mistakes

- **"Deployed" = done**, with nobody watching what happens next.
- **Rollbacks that require rebuilding** or that fail because the schema changed.
- **Investigating for an hour while users are affected** instead of rolling back.
- **Using DORA metrics as targets for individuals**, which leads to gaming.

## Try it

1. After a deployment, p99 latency doubles but errors don't increase. Should you roll back?
2. Name two changes that would make rollbacks faster and safer in a team that currently rebuilds the previous version from source.

Possible answers: 1. Usually yes, if it affects users (check SLO burn and business metrics): roll back first since the change is the likely cause, then investigate the slowdown in staging or with traces. If the latency is within the SLO and clearly understood (for example a cache warming), monitor closely instead. 2. Keep immutable, versioned artifacts in the registry so rollback is a redeploy of the previous digest (one command/button), and make schema changes expand-and-contract so the previous version still works with the database; feature flags for risky features add an even faster switch.

## Summary

- Verify every deployment: health, smoke tests, metric comparison, logs; annotate dashboards.
- Roll back first when users are hurt and the cause isn't clear; make rollback one command; roll forward or flip flags when appropriate.
- Compute DORA metrics from deployment and incident data and use them to improve the system, not to judge people.

## Key terms

- **Smoke test:** A small test of critical paths after deployment.
- **Rollback / roll forward:** Returning to the previous version / deploying a fix.
- **Deployment annotation:** A marker of a release on monitoring graphs.
- **Change failure rate:** Share of deployments causing failures.
- **Recovery time:** Time to restore service after a failed deployment.
