---
title: Synthetic and real-user monitoring
module: 5
position: 2
minutes: 25
objectives:
  - Check availability and certificates from outside with probes
  - Script user journeys as synthetic checks
  - Measure real users' experience with Core Web Vitals
  - Combine both views for web and mobile apps
skills: [metrics-monitoring]
sources:
  - title: "Prometheus blackbox_exporter"
    url: https://github.com/prometheus/blackbox_exporter
  - title: "web.dev: Web Vitals"
    url: https://web.dev/articles/vitals
  - title: "Grafana k6 documentation: Browser module"
    url: https://grafana.com/docs/k6/latest/using-k6-browser/
---

## Why this matters

Server-side metrics only see requests that reach your servers. If DNS is broken, the certificate expired, the CDN is down in one country, or the page is slow because of a huge JavaScript bundle on cheap phones over 3G, your backend dashboards look perfect while users suffer. You need views from **outside** and from **real users**.

## Synthetic monitoring

**Synthetic checks** are scripted requests run regularly from one or more locations, whether or not real users are active.

- **Uptime and protocol probes:** HTTP status and content, TCP ports, DNS answers, ICMP.
- **Certificate expiry.**
- **User journeys:** a scripted browser signs in, searches, adds to cart.

With Prometheus, the **blackbox_exporter** probes targets:

```yaml
# blackbox.yml (module definitions)
modules:
  http_2xx_with_text:
    prober: http
    timeout: 5s
    http:
      valid_status_codes: [200]
      fail_if_body_not_matches_regexp: ["Add to cart"]
      preferred_ip_protocol: ip4
```

```yaml
# prometheus.yml scrape job
- job_name: blackbox-http
  metrics_path: /probe
  params: { module: [http_2xx_with_text] }
  static_configs:
    - targets: [https://shop.example.com/, https://shop.example.com/api/health]
  relabel_configs:
    - { source_labels: [__address__], target_label: __param_target }
    - { source_labels: [__param_target], target_label: instance }
    - { target_label: __address__, replacement: blackbox-exporter:9115 }
```

```promql
probe_success == 0                                                   # site down from this location
probe_duration_seconds                                               # response time from outside
(probe_ssl_earliest_cert_expiry - time()) / 86400 < 14               # certificate expires within 14 days
```

Run probes from **several regions or networks** (a small VM in each, or a hosted service such as Grafana Synthetic Monitoring, UptimeRobot, Checkly, cloud synthetic tools), because "it works from our office" isn't proof. For full journeys, **k6 browser** or **Playwright** scripts run on a schedule.

Keep synthetic checks gentle, use test accounts, and make sure they don't create real orders or skew business metrics (tag their traffic).

## Real-user monitoring (RUM)

**RUM** collects measurements from actual users' browsers or apps: page load times, errors, which devices and networks they use. For the web, Google's **Core Web Vitals**:

- **LCP (Largest Contentful Paint):** when the main content appears. Good ≤ 2.5 s.
- **INP (Interaction to Next Paint):** how quickly the page responds to taps and clicks. Good ≤ 200 ms.
- **CLS (Cumulative Layout Shift):** how much the layout jumps. Good ≤ 0.1.

Measured at the **75th percentile** of page loads. Collect them with the `web-vitals` JavaScript library sending to your backend, Grafana Faro, OpenTelemetry for the browser, or commercial RUM. Mobile apps use SDKs (Firebase Performance, Sentry, OpenTelemetry for Android/iOS) and track crash-free sessions and app start time.

RUM reveals what synthetics can't: "users on 3G in rural areas wait 9 seconds for LCP", "the new checkout page throws a JavaScript error in an old browser".

Respect privacy: collect performance data, not personal content; follow consent rules and anonymise where needed.

## Using both

| | Synthetic | Real user |
| --- | --- | --- |
| Works with no traffic (night, new feature) | Yes | No |
| Consistent baseline for comparisons | Yes | Varies with users |
| Shows real devices, networks, locations | Only those you script | Yes |
| Catches DNS, TLS, CDN problems | Yes | Yes (as failed or slow loads) |

Alert on synthetic failures from multiple locations (one failing location may be the probe's network), and track RUM percentiles as SLIs for front-end experience.

## Common mistakes

- **Probing only from inside your own network.**
- **Probes that hit `/health` only**, while the real page is broken.
- **Synthetic orders polluting business data.**
- **Ignoring mobile and slow networks**, where most users in many countries are.

## Try it

1. Your status page says "all systems operational" but users in one country can't reach the site. What monitoring gap explains this, and how do you close it?
2. Which Web Vital would you look at if users complain that buttons "don't react" after the page loads?

Possible answers: 1. Checks run only from one location (or only server-side metrics), so a regional DNS, CDN or network problem is invisible. Add synthetic probes from several regions (including that country if possible) and RUM data broken down by country. 2. INP (Interaction to Next Paint): long JavaScript tasks block the main thread and delay responses to input.

## Summary

- Synthetic checks probe availability, content, certificates and journeys from outside on a schedule; use several locations.
- RUM measures real users' experience: Core Web Vitals (LCP, INP, CLS at p75), errors, mobile performance.
- Combine them, alert on multi-location failures, and keep test traffic and privacy under control.

## Key terms

- **Synthetic monitoring:** Scripted checks simulating users.
- **blackbox_exporter:** A Prometheus exporter that probes endpoints from outside.
- **Real-user monitoring (RUM):** Measuring actual users' experience.
- **Core Web Vitals:** LCP, INP and CLS web experience metrics.
- **LCP / INP / CLS:** Loading, interactivity and visual stability measures.
