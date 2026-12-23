---
title: Monitoring network services
module: 5
position: 1
minutes: 35
objectives:
  - Monitor availability and performance
  - Use SNMP, Prometheus and synthetic checks
  - Design useful alerts
skills: [network-service-operations]
sources:
  - title: "Prometheus documentation: blackbox exporter"
    url: https://github.com/prometheus/blackbox_exporter
  - title: "Google SRE book: Monitoring distributed systems"
    url: https://sre.google/sre-book/monitoring-distributed-systems/
  - title: "Zabbix documentation"
    url: https://www.zabbix.com/documentation/current/en/manual
---

## Why this matters

You want to learn about an outage from your monitoring, not from the CEO. Good monitoring tells you that a service is down or degrading, roughly where, and how many users are affected, while waking nobody up for things that don't matter. Bad monitoring either misses real problems or floods people with alerts until they ignore them all.

## What to monitor

- **Synthetic (black-box) checks** from where users are: DNS resolves, TCP port opens, HTTPS returns 200 with expected content, certificate valid for more than N days, SMTP banner, VPN reachable. Run from several locations (offices, cloud).
- **Service metrics (white-box)**: request rates, error rates, latency percentiles, queue lengths, DHCP pool utilisation, DNS query rates and SERVFAILs, NTP offset.
- **Infrastructure**: interface traffic, errors and discards, CPU/memory of devices, link status, via **SNMP** (polling, traps), streaming telemetry, or agents (node_exporter, Zabbix agent).
- **The four golden signals** for any service: **latency, traffic, errors, saturation**.

Tools: Zabbix, Prometheus with Grafana and Alertmanager, Nagios/Icinga, LibreNMS, PRTG, cloud monitoring; many Russian organisations use Zabbix widely.

## A synthetic check

A minimal version of what a blackbox exporter does, checking a local service on several dimensions:

```python
import http.server, socket, ssl, threading, time

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path == "/slow": time.sleep(1.2)
        body = b"status: ok" if self.path != "/broken" else b"database unavailable"
        self.send_response(200 if self.path != "/broken" else 503); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

srv = http.server.ThreadingHTTPServer(("127.0.0.1", 18090), Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()

def probe(path, expect=b"status: ok", timeout=1.0, slow_ms=500):
    t0 = time.perf_counter()
    try:
        s = socket.create_connection(("127.0.0.1", 18090), timeout=timeout)
        s.sendall(f"GET {path} HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n".encode())
        data = b""
        while chunk := s.recv(4096): data += chunk
        s.close()
    except socket.timeout:
        return "FAIL", "timeout"
    ms = (time.perf_counter() - t0) * 1000
    code = int(data.split(b" ")[1])
    if code != 200: return "FAIL", f"HTTP {code}"
    if expect not in data: return "FAIL", "content check failed"
    return ("WARN" if ms > slow_ms else "OK"), f"HTTP {code}"

for path in ["/", "/slow", "/broken"]:
    state, detail = probe(path)
    print(f"{path:8} {state:4} {detail}")
srv.shutdown()
```

```text
/        OK   HTTP 200
/slow    FAIL timeout
/broken  FAIL HTTP 503
```

The `/slow` endpoint is reported as a timeout (the probe gives up after one second, as users effectively do), and `/broken` fails on its 503 status (its "database unavailable" body would fail the content check too). A content check matters: many broken apps still return 200 with an error page.

## Alerts that work

- **Alert on symptoms users feel** (site down, error rate above 2% for 5 minutes, p95 latency above target), and use cause metrics (CPU, disk) for dashboards and early warnings.
- **Require persistence**: "3 failed checks in a row from 2 locations" avoids paging for one lost packet.
- **Every alert is actionable** and links to a **runbook** (lesson 6.2).
- **Severity and routing**: pages only for user-impacting problems; tickets or chat for the rest.
- **Group and deduplicate** with dependencies: if the branch router is down, suppress alerts for everything behind it.
- **Certificates and domains**: warn 30 and 14 days before expiry.
- **Review** alerts monthly: delete noisy ones, add ones for incidents that monitoring missed.

## Availability numbers

| Availability | Downtime per month (30 days) | Per year |
|---|---|---|
| 99% | 7.2 hours | 3.65 days |
| 99.9% | 43 minutes | 8.8 hours |
| 99.95% | 22 minutes | 4.4 hours |
| 99.99% | 4.3 minutes | 53 minutes |

A service depending on several components in series is less available than each of them: three components at 99.9% give about 99.7% together, which is why redundancy (lesson 4.3) matters.

## Common mistakes

- **Monitoring only from inside the data centre**, missing problems users see.
- **Alert floods** from cause metrics, leading to alert fatigue.
- **Checks without content verification.**
- **No dependency suppression.**
- **Never revisiting alerts** after incidents.

## Try it

Design monitoring for the company's public website and internal DNS servers.

Possible answer: website: synthetic HTTPS checks every minute from two external locations and one office (status 200, expected text, response under 1 s, certificate valid > 14 days), page after 3 consecutive failures from 2 locations; request rate, 5xx rate and p95 latency from the reverse proxy logs/metrics with alerts on error rate > 2% for 5 minutes. DNS: synthetic queries for key internal names against each server (correct answer, under 50 ms), alerts if any server fails for 3 minutes and pages if all fail; query rate and SERVFAIL rate metrics; server health via agent. Each alert links to a runbook.

## Summary

- Combine synthetic checks from user locations, service metrics (golden signals) and infrastructure metrics (SNMP, agents).
- Check content, not just status, and treat slow as failing when users would.
- Alert on user-facing symptoms with persistence, runbooks, severity routing and dependency suppression; understand availability targets and how dependencies multiply.

## Key terms

- **Synthetic check:** A scripted test acting like a user.
- **Golden signals:** Latency, traffic, errors, saturation.
- **SNMP:** Simple Network Management Protocol for device monitoring.
- **Alert fatigue:** Ignoring alerts because there are too many.
- **Runbook:** Step-by-step instructions for handling an alert.
- **Availability:** Share of time a service works as intended.
