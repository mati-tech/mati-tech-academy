---
title: Web and frontend performance
module: 5
position: 3
minutes: 35
objectives:
  - Measure Core Web Vitals
  - Optimise loading and rendering
  - Use real-user monitoring
skills: [performance-testing, performance-tuning-capacity]
sources:
  - title: "web.dev: Web Vitals"
    url: https://web.dev/articles/vitals
  - title: "web.dev: Optimize Largest Contentful Paint"
    url: https://web.dev/articles/optimize-lcp
  - title: "MDN: Performance API"
    url: https://developer.mozilla.org/en-US/docs/Web/API/Performance_API
---

## Why this matters

For many products, most of the user-visible delay happens in the browser, not on the server: downloading large images and scripts over mobile networks, executing JavaScript on modest phones, rendering, layout shifts as ads load. A fast API doesn't help if the page needs 4 MB of JavaScript before it responds to a tap. Google's **Core Web Vitals** define user-centred metrics, and they also affect search ranking.

## Core Web Vitals

| Metric | Measures | "Good" at the 75th percentile of page loads |
|---|---|---|
| **LCP** (Largest Contentful Paint) | Loading: when the main content appears | ≤ 2.5 s |
| **INP** (Interaction to Next Paint) | Responsiveness to clicks, taps and keys | ≤ 200 ms |
| **CLS** (Cumulative Layout Shift) | Visual stability | ≤ 0.1 |

Supporting metrics: **TTFB** (time to first byte: server and network), **FCP** (first contentful paint), total blocking time in lab tests.

## Lab versus field data

- **Lab** (Lighthouse, WebPageTest, Chrome DevTools): repeatable, good for debugging; one device and network profile.
- **Field / real-user monitoring (RUM)** (the `web-vitals` library, Chrome UX Report, commercial RUM): real users' devices and networks; what matters for users and rankings. Assess at p75 and by segment.

```python
import numpy as np
rng = np.random.default_rng(5)
segments = {  # simulated RUM samples: (count, median LCP seconds, spread)
    "desktop, fibre": (6000, 1.4, 0.35),
    "mobile, 4G, recent phone": (8000, 2.1, 0.4),
    "mobile, 3G or weak 4G, budget phone": (3000, 3.6, 0.45),
}
all_lcp = []
print(f"{'segment':38} {'p75 LCP':>8}  rating")
rate = lambda v: "good" if v <= 2.5 else "needs improvement" if v <= 4.0 else "poor"
for name, (n, med, sd) in segments.items():
    lcp = rng.lognormal(np.log(med), sd, n); all_lcp.append(lcp)
    print(f"{name:38} {np.percentile(lcp, 75):7.2f}s  {rate(np.percentile(lcp, 75))}")
overall = np.percentile(np.concatenate(all_lcp), 75)
print(f"{'all page loads':38} {overall:7.2f}s  {rate(overall)}")

# LCP image: effect of compressing a 1.8 MB hero image to 250 KB on a 5 Mbit/s connection
for size_kb in (1800, 250):
    print(f"hero image {size_kb:5} KB: about {size_kb * 8 / 5000:.1f} s to download at 5 Mbit/s")
```

```text
segment                                 p75 LCP  rating
desktop, fibre                            1.80s  good
mobile, 4G, recent phone                  2.78s  needs improvement
mobile, 3G or weak 4G, budget phone       4.87s  poor
all page loads                            2.79s  needs improvement
hero image  1800 KB: about 2.9 s to download at 5 Mbit/s
hero image   250 KB: about 0.4 s to download at 5 Mbit/s
```

Overall p75 LCP is 2.8 s, just above the 2.5 s "good" threshold. Only desktop users are fine; mobile users on recent phones need improvement, and users on slower phones and networks have a poor experience (4.9 s), often exactly the customers in regions or price segments the business wants to grow. Segmenting RUM data shows where to focus; compressing an oversized hero image alone could save seconds for exactly those users.

## Optimising

- **LCP**: fast TTFB (caching, CDN, server performance); prioritise the LCP resource (`fetchpriority="high"`, preload); compress and size images correctly (AVIF/WebP, responsive `srcset`); avoid render-blocking CSS and JavaScript; server-side rendering or static generation for content pages.
- **INP**: reduce JavaScript (code splitting, removing unused libraries); break long tasks (over 50 ms) into smaller ones; defer non-urgent work; avoid heavy work in event handlers; use web workers for computation.
- **CLS**: set width and height on images and embeds; reserve space for ads and banners; avoid inserting content above existing content; use `font-display` carefully.
- **Network**: HTTP/2 or HTTP/3, compression (Brotli), caching headers, fewer third-party scripts (each analytics or chat widget costs).
- **Budgets**: set performance budgets (for example under 170 KB of compressed JavaScript for the initial route) and enforce them in CI with Lighthouse CI.

## Common mistakes

- **Testing only on fast developer laptops and office Wi-Fi.**
- **Lab scores as the only measure** without field data.
- **Unoptimised hero images.**
- **Third-party scripts** added without measuring.
- **Ignoring INP** in JavaScript-heavy apps.

## Try it

RUM shows p75 INP of 450 ms on the product page for mobile users. Lighthouse in the lab looks fine. What would you investigate?

Possible answer: lab tests rarely include real interactions on slow phones. Use the `web-vitals` attribution build or RUM tooling to find which interactions are slow and which scripts run then; record a DevTools performance profile with CPU throttling (4–6× slowdown) while tapping "add to cart" or opening the gallery; look for long tasks from third-party scripts, hydration, or heavy event handlers; then split or defer work, reduce JavaScript and re-measure in the field.

## Summary

- Core Web Vitals (LCP, INP, CLS at p75) measure loading, responsiveness and stability from the user's point of view.
- Combine lab tools for debugging with field RUM data segmented by device and network.
- Optimise images and critical resources, reduce and split JavaScript, reserve layout space, limit third parties, and enforce budgets.

## Key terms

- **Core Web Vitals:** Google's user-centred web performance metrics.
- **LCP / INP / CLS:** Largest Contentful Paint / Interaction to Next Paint / Cumulative Layout Shift.
- **TTFB:** Time to first byte.
- **Real-user monitoring (RUM):** Collecting performance data from real users.
- **Long task:** Main-thread work over 50 ms.
- **Performance budget:** A limit on page weight or metrics enforced in development.
